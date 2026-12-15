import unittest, tempfile, json, wave, subprocess, io, contextlib
from pathlib import Path
from unittest.mock import patch
from orchestrator import timeline as t, handoff as h, quality as q, gates, coverage, workspace as ws
import pipeline as p

CUTS=[dict(id="C1",source="A",in_seconds=1.2,out_seconds=5.2),
      dict(id="C2",source="B",in_seconds=2,out_seconds=5.5)]

class GuardTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.d=self.root/"jp01"
        p.layout(self.d,p.SLOTS["jp01"])

    def table(self,key,data):
        f="artifacts/"+key+".csv"
        (self.d/f).write_text(h.csvdata(h.SCHEMAS[f].split(","),data),encoding="utf-8",newline="")

    def test_cut_times_and_ffmpeg_decode(self):
        block=t.conform(CUTS,30)
        self.assertEqual([(c["start"],c["end"]) for c in block],[(0,120),(120,225)])
        self.assertEqual([float(t.ratio(c["source_in"])) for c in block],[1.2,2])
        cmd=["ffmpeg","-nostdin","-loglevel","error"]
        # Each input changes colour just before the trim. Wrong media offset shows black.
        for color,second in (("red",1.2),("blue",2)):
            cmd+=["-f","lavfi","-i",f"color=black:s=160x90:r=30:d={second}[a];color={color}:s=160x90:r=30:d=4[b];[a][b]concat=n=2:v=1:a=0"]
        f=self.d/"renders/final.mp4"
        cmd+=["-f","lavfi","-i","sine=frequency=440:sample_rate=48000:duration=7.5",
              "-filter_complex",t.picture_graph(block,30,(160,90)),"-map","[picture]","-map","2:a",
              "-r","30","-c:v","libx264","-preset","ultrafast","-ac","2","-c:a","aac",str(f)]
        subprocess.run(cmd,check=True)
        cfg=dict(size=[160,90],fps="30",seconds=[7.5,7.5],contract=3)
        report=q.measure(f,cfg,h.probe)
        self.assertEqual(report["frames"],225)
        raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(f),"-vf","scale=1:1,format=rgb24","-f","rawvideo","-"])
        self.assertEqual(len(raw),675)
        self.assertTrue(all(raw[i*3]>200 for i in range(120)))
        self.assertTrue(all(raw[i*3+2]>200 for i in range(120,225)))

    def test_schema_examples(self):
        subprocess.run([str(p.PY),"-X","utf8","-c","import json,sys;from schemas.artifacts import validate_artifact; "
            "[validate_artifact(k,v) for k,v in json.load(open(sys.argv[1])).items()]",
            str(p.ROOT/"docs/schema-examples.json")],cwd=p.OM,check=True)

    def test_full_technical_flow(self):
        # Entirely isolated reduced contract. No project, rights, or approval outside this test.
        d=self.d=self.root/"w01"
        store=self.root/"media"
        cfg=dict(ws.settings(p.CFG,"w01","episode",self.root)[1],media=str(store),seconds=[7,8],size=[160,90])
        def checkpoint(stage,key,obj,gate=True,stop=False):
            path="artifacts/"+key+".json"
            (d/path).write_text(json.dumps(obj),encoding="utf-8")
            note=dict(stage=stage,files={key:path},status="awaiting_human")
            def send(): return p.om("w01","checkpoint",note=json.dumps(note),quiet=True)
            if stop:
                with self.assertRaises(ValueError): send()
                return
            if gate:
                review=send()["review"]
                note["approval"]=dict(decision="approved",by="owner",version=review["revision"],
                                      scope=review["scope"],ref="TEMP TEST ONLY",budget_usd=0)
            note["status"]="completed"
            return send()
        with patch.object(p,"PROJECTS",self.root),patch.object(ws,"settings",return_value=(d,cfg)):
            p.om("w01","start","TEST",quiet=True)
            docs=ws.read(p.ROOT/"docs/schema-examples.json")
            checkpoint("idea","brief",dict(docs["brief"],target_duration_seconds=7.5))
            self.table("dialogue",[dict(line="L",scene="S1",speaker="Test",text="TEST",gap_ms=0)])
            self.table("facts",[dict(fact_id="F",claim="test",source_url="https://example.org/test",locator="1",
                                    scope="test",checked_on="2025-01-01",review="OK")])
            self.table("shots",[dict(shot="Q1",chapter="CH1",asset_id="A1",start_line="L",offset_ms=0,duration_ms=7500,
                                    source_in_ms=0,action="test",cut_reason="test",sound="test",fact_id="F")])
            needs=[dict(need="Q"+str(i),chapter="CH1",priority="must",seconds=7.5,provider="envato",item_id=i,
                     url=f"https://envato.com/item-{i}",backup_url=f"https://artgrid.io/other-{i}",origin_group=i,
                     in_ms=0,out_ms=9000,species="x",region="y",season="z",behaviour="a",evidence="test",review="OK",minutes=1)
                     for i in range(1,21)]
            self.table("supply",needs)
            (d/"artifacts/SPEC.md").write_text("TEST")
            docs["scene_plan"]["scenes"][0]["end_seconds"]=7.5
            checkpoint("scene_plan","scene_plan",docs["scene_plan"])
            src=store/"inbox/stock/A1.mp4"
            vo=store/"inbox/genmax"/(h.voice(d)[0]["stem"]+".wav")
            f=store/"renders/final.mp4"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=s=160x90:r=30:d=7.5",
                "-f","lavfi","-i","sine=frequency=440:sample_rate=48000:duration=7.5","-map","0:v","-map","1:a",
                "-c:v","libx264","-preset","ultrafast","-ac","2","-c:a","aac",str(src),"-map","1:a",str(vo)],check=True)
            url=needs[0]["url"]
            self.table("sources",[dict(asset_id="A1",shot="Q1",provider="envato",query="test",url=url,preview_in=0,
                preview_out=7.5,match_note="test",checked_on="2025-01-01",file=src.name)])
            items=[("A1",src,"video",url),("V1",vo,"narration","manual")]
            (store/"inbox/licenses/test.txt").write_text("TEST ONLY")
            self.table("rights",[dict(asset_id=k,file=x.name,origin=u,license_record="test.txt",review="OK") for k,x,_,u in items])
            self.table("clearance",[dict(asset_id=k,sha256=ws.digest(x),project="w01",item_id="1",variant="test",
                scope="commercial-youtube",credit="test",reviewer="test",checked_on="2025-01-01",result="OK") for k,x,_,_ in items])
            assets=dict(version="1.0",assets=[dict(id=k,type=typ,path=x.relative_to(store).as_posix(),source_tool="test",
                        scene_id="S1") for k,x,typ,_ in items])
            checkpoint("assets","asset_manifest",assets)
            edit=dict(version="1.0",cuts=[dict(id="Q1",source="A1",in_seconds=0,out_seconds=7.5)],
                      audio=dict(narration=dict(segments=[dict(asset_id="V1",start_seconds=0)])),render_runtime="ffmpeg")
            checkpoint("edit","edit_decisions",edit,stop=True)
            edit["metadata"]={"editor":"capcut-cli"}
            self.assertEqual(checkpoint("edit","edit_decisions",edit)["capcut"]["status"],"build-draft")
            self.assertFalse(list((d/"artifacts").glob("*.ffscript")))
            out=docs["render_report"]
            out["outputs"][0].update(resolution="160x90",duration_seconds=7.5)
            checkpoint("compose","render_report",out,stop=True)
            with patch("sys.argv",["pipeline.py","capcut-project","w01"]),contextlib.redirect_stdout(io.StringIO()):
                result=p.main()
                self.assertEqual(result["frames"],225)
                self.assertEqual(p.main(),result)
            self.assertEqual(p.om("w01","plan",quiet=True)["capcut"]["status"],"owner-export")
            checkpoint("compose","render_report",out,stop=True)
            self.assertEqual(p.om("w01","plan",quiet=True)["delivery"],"blocked")
            f.write_bytes(src.read_bytes())
            self.assertEqual(p.om("w01","plan",quiet=True)["capcut"]["status"],"verify-export")
            with contextlib.redirect_stdout(io.StringIO()): qa=h.master(d,cfg)
            (d/"publish/final.srt").write_text("1\n00:00:00,000 --> 00:00:07,500\nTEST")
            for log in ("REVIEW.md","render-log.txt"): (d/"artifacts"/log).write_text("TEST")
            self.table("cost",[dict(minutes=1,usd=0)])
            self.table("review",[dict(stage=stage,version=qa["sha256"],timecode="0",issue="test",reviewer="test",result="OK")
                for stage in "full audio sync captions rights content mobile recovery geography signals capcut".split()])
            self.table("packaging",[dict.fromkeys(h.SCHEMAS["artifacts/packaging.csv"].split(","),"OK")])
            self.assertEqual(checkpoint("compose","render_report",out)["delivery"],"episode")
            f.write_bytes(b"x"*f.stat().st_size)
            state=p.om("w01","plan",quiet=True)
            self.assertEqual((state["next"],state["delivery"]),("compose","blocked"))

    def test_capcut_uhd_editable(self):
        from orchestrator import capcut
        d=self.root/"w01/pilots/chapters"
        p.layout(d,p.SLOTS["w01"])
        root=self.root/"media W"
        ws.setup_media(root,"w")
        cfg=dict(ws.settings(p.CFG,"w01","chapters",self.root)[1],media=str(root))
        (d/"contract.json").write_text(json.dumps(cfg))
        store=root/"edit/capcut"
        clip=root/"inbox/stock/clip.mp4"
        music=root/"assets/music/nhạc.wav"
        pic=root/"assets/images/map.png"
        subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=blue:s=3840x2160:r=30:d=3",
            "-f","lavfi","-i","sine=frequency=300:sample_rate=48000:duration=2",
            "-map","0:v","-c:v","libx264","-threads","2","-preset","ultrafast",str(clip),
            "-map","1:a",str(music),"-map","0:v","-frames:v","1",str(pic)],check=True)
        edits=[dict(id="Q1",source="A",in_seconds=.5,out_seconds=1.5),
               dict(id="Q2",source="A",in_seconds=1,out_seconds=3,speed=2)]
        a,b=t.conform(edits,30)
        inv={key:dict(path=f.relative_to(root).as_posix(),sha256=ws.digest(f))
             for key,f in (("A",clip),("B",music),("P",pic))}
        edl=dict(frames=60,chapters={"CH1":[a],"CH2":[b]},fps="30",inventory=inv)
        edit=dict(cuts=edits,metadata=dict(editor="capcut-cli"),
            overlays=[dict(asset_id="P",start_seconds=.5,end_seconds=1.5,position=dict(x=0,y=0),opacity=.75)],
            audio=dict(narration=dict(segments=[dict(asset_id="B",start_seconds=0)]),
                music=dict(asset_id="B",volume=.3,fade_in_seconds=.1,fade_out_seconds=.2),
                sfx=[dict(asset_id="B",volume=.15,start_seconds=.5)]))
        edl["capcut"]=capcut.specification(cfg,edl,edit)
        t.save(d,edl)
        capcut.build(d,edl,15,check_only=True)
        self.assertFalse(list(store.glob("*/draft_content.json")))
        with self.assertRaises(ValueError): capcut.build(d,edl,15,"../bad")
        capcut.run("init","Blank","--drafts",store,store=store)
        result=capcut.build(d,edl,15,"Blank")
        self.assertEqual(capcut.build(d,edl,15,check_only=True),result)
        self.assertEqual(result["lint"]["errors"],0)
        draft=store/"Blank/draft_content.json"
        obj=ws.read(draft)
        self.assertEqual([tr["name"] for tr in obj["tracks"]],["Wildlife","Graphics","GenMax","Music","Ambience"])
        self.assertEqual(obj["canvas_config"]["width"],3840)
        self.assertEqual(len(obj["materials"]["audio_fades"]),1)
        self.assertEqual(obj["tracks"][0]["segments"][1]["target_timerange"]["start"],1000000)
        self.assertFalse((root/"renders/final.mp4").exists())
        before=ws.digest(draft)
        edit["metadata"]["capcut"]={"revision":"v2"}
        edl2={k:v for k,v in edl.items() if k!="capcut"}
        edl2["capcut"]=capcut.specification(cfg,edl2,edit)
        t.save(d,edl2)
        with self.assertRaises(ValueError): capcut.build(d,edl2,15,"Blank")
        self.assertEqual(ws.digest(draft),before)
        Path(obj["materials"]["videos"][0]["path"]).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError,"byte media"):
            capcut.verify_project(root,draft.parent,draft,edl)

    def test_capcut_scope(self):
        for kind in ("jp","d"):
            self.assertEqual(ws.settings(p.CFG,kind+"01","pilot",self.root)[1]["runtime"],"hyperframes")
            with patch("sys.argv",["pipeline.py","capcut-project",kind+"01","--scope","pilot"]):
                with self.assertRaisesRegex(ValueError,"chỉ dành cho W"): p.main()
        for name in ("w01","w02"):
            for scope in ("benchmark","chapters","episode"):
                cfg=ws.settings(p.CFG,name,scope,self.root)[1]
                self.assertEqual((cfg["runtime"],cfg["export_by"]),("capcut-cli","owner"))
                with patch("sys.argv",["pipeline.py","capcut-project",name,"--scope",scope]),patch.object(p,"PROJECTS",self.root):
                    with self.assertRaisesRegex(ValueError,"Chưa có lệnh"): p.main()
        self.assertFalse(list(self.root.rglob("project.json")))

    def test_hyperframes_attrs_and_staging(self):
        d=self.d
        root=d/"edit/hyperframes/CH1"
        root.mkdir()
        assets={}
        for key in ("A","B"):
            f=root/(key+".mp4")
            f.write_bytes(key.encode())
            assets[key]=dict(sha256=ws.digest(f),stage_as=f.name)
        frames=t.conform(CUTS,30)
        for c,pos in zip(frames,(0,4)):
            c["attrs"]={"data-start":pos,"data-duration":c["frames"]/30,
                        "data-media-start":float(t.ratio(c["source_in"])),"data-playback-rate":1}
        html=('<div data-composition-id="main" data-width="1920" data-height="1080" data-duration="7.5">'
              '<video id="C1" src="A.mp4" data-start="0" data-duration="4" data-media-start="1.2"></video>'
              '<video id="C2" src="B.mp4" data-start="4" data-duration="3.5" data-media-start="2"></video></div>')
        edl=dict(chapters=dict(CH1=frames),inventory=assets)
        index=root/"index.html"
        index.write_text(html)
        with self.assertRaisesRegex(ValueError,"hyperframes.json"): t.check_html(d,edl)
        t.desktop_project(d,"CH1",prepare=True)
        files=t.check_html(d,edl)
        for name in ("hyperframes.json","meta.json","package.json"):
            self.assertIn(root/name,files)
        index.write_text(html.replace('data-start="4"','data-start="2"'))
        with self.assertRaisesRegex(ValueError,"data-start"): t.check_html(d,edl)
        index.write_text(html)
        (root/"B.mp4").write_bytes(b"C")
        with self.assertRaisesRegex(ValueError,"staged"): t.check_html(d,edl)

    def test_hf_edl_prepares_chapters_and_preserves_edits(self):
        d=self.d
        (d/"contract.json").write_text(json.dumps(dict(runtime="hyperframes",media=str(d))))
        edl=dict(chapters={"CH1":[],"CH2":[]})
        t.save(d,edl)
        root=d/"edit/hyperframes"
        for name in edl["chapters"]:
            chapter=root/name
            self.assertEqual(ws.read(chapter/"meta.json")["id"],name)
            self.assertEqual(ws.read(chapter/"package.json")["name"],name.lower())
            self.assertEqual(ws.read(chapter/"hyperframes.json")["paths"]["assets"],"assets")
            self.assertFalse((chapter/"index.html").exists())
        (root/"CH1/meta.json").write_text('{"id":"custom","name":"Edited"}')
        (root/"CH1/index.html").write_text("edited by owner")
        before={f:ws.digest(f) for f in root.glob("*/*")}
        (root/"CH2/package.json").unlink()
        t.save(d,edl)
        self.assertEqual(before,{f:ws.digest(f) for f in root.glob("*/*")})

    def test_hf_existing_draft_scope_and_no_clobber(self):
        base=self.d/"pilots/pilot/edit/hyperframes/P01"
        base.mkdir(parents=True)
        index=base/"index.html"
        index.write_text('<div data-composition-id="film" data-width="1920" data-height="1080" data-duration="112.4"></div>')
        args=["pipeline.py","hf-project","jp01","--scope","pilot","--folder","P01"]
        info=dict(width=1920,height=1080,duration=112.4,tracks=3,elements=5)
        result=subprocess.CompletedProcess([],0,stdout=json.dumps(info))
        with patch.object(p,"PROJECTS",self.root),patch("sys.argv",args),patch("subprocess.run",return_value=result) as run:
            p.main()
            self.assertEqual(run.call_args.kwargs["cwd"],base)
            self.assertFalse((self.d/"edit/hyperframes/P01").exists())
            self.assertFalse((self.d/"pilots/pilot/project.json").exists())
            result.stdout=json.dumps(dict(info,tracks=0))
            with self.assertRaisesRegex(ValueError,"Timeline"): p.main()
            (base/"hyperframes.json").unlink()
            (base/"meta.json").write_text("broken")
            with self.assertRaisesRegex(ValueError,"meta.json"): p.main()
            self.assertEqual((base/"meta.json").read_text(),"broken")
            self.assertFalse((base/"hyperframes.json").exists())

    def test_hf_rejects_wrong_folders_and_empty_index(self):
        base=self.d/"edit/hyperframes/JP01"
        base.mkdir()
        with self.assertRaises(ValueError): t.desktop_project(self.d,"../JP01",prepare=True)
        with self.assertRaisesRegex(ValueError,"index.html"): t.desktop_project(self.d,"JP01",prepare=True)
        (base/"index.html").write_text("<html></html>")
        with self.assertRaisesRegex(ValueError,"composition-id"): t.desktop_project(self.d,"JP01",prepare=True)
        self.assertFalse((base/"meta.json").exists())

    def test_offline_discovery(self):
        from orchestrator.discovery import queries,collect,discover
        cfg=ws.settings(p.CFG,"w01","episode",self.root)[1]
        with patch("subprocess.run") as run:
            with self.assertRaises(ValueError): discover(self.d,cfg)
            run.assert_not_called()
        plan=dict(episode="w01",scope="episode",needs=[dict(need="Q01",queries={"en":["test","TEST"],"ja":["テスト"]})])
        jobs=queries(plan,cfg)
        self.assertEqual(len(jobs),2)
        hit=dict(item_id="ABC1234",url="https://elements.envato.com/test-ABC1234",title="TEST")
        data=collect([dict(**job,status="candidates",provider="envato",hits=[hit]) for job in jobs])
        self.assertEqual(len(data["candidates"]),1)
        self.assertEqual(len(data["candidates"][0]["queries"]),2)
        self.assertEqual(data["candidates"][0]["status"],"unverified")

    def test_invalid_time(self):
        for speed in (0,-1,11):
            with self.assertRaises(ValueError): t.conform([dict(CUTS[0],speed=speed)],30)
        with self.assertRaises(ValueError): t.conform([dict(CUTS[0],out_seconds=1)],30)
        with self.assertRaises(ValueError): gates.timed([dict(id="S1",start_seconds=5,end_seconds=1)])
        cuts=[dict(CUTS[0],speed=2)]*200
        self.assertEqual(t.conform(cuts,"30000/1001")[-1]["end"],round(400*30000/1001))

    def test_om_bad_brief_and_config(self):
        with patch.object(p,"PROJECTS",self.root):
            p.om("d01","start","TEST",quiet=True)
            d=self.root/"d01"
            (d/"artifacts/test.json").write_text(json.dumps(dict(version="1.0",title="TEST",hook="TEST",key_points=["TEST"],
                 tone="TEST",style="TEST",target_platform="youtube",target_duration_seconds=1)))
            note=dict(stage="idea",status="awaiting_human",files={"brief":"artifacts/test.json"})
            with self.assertRaisesRegex(ValueError,"Brief"): p.om("d01","checkpoint",note=json.dumps(note))
            note=dict(stage="idea",status="in_progress")
            self.assertEqual(p.om("d01","checkpoint",note=json.dumps(note),quiet=True)["status"],"in_progress")
            with patch.dict(p.SLOTS["d01"],pipeline="documentary-montage"):
                with self.assertRaises(ValueError): p.om("d01","plan")
            (d/"project.json").write_text("{")
            self.assertIn("Lỗi",p.state(d))
            with self.assertRaises(ValueError): p.om("d01","plan")

    def test_pts_and_missing_final(self):
        f=self.d/"renders/final.mp4"
        cfg=dict(fps="30",seconds=[5400,7200],size=[3840,2160])
        with self.assertRaisesRegex(ValueError,"phim"): q.final_review(self.d,cfg,self.d,{}, {})
        f.write_bytes(b"invalid")
        streams=(dict(start_time="4",duration="5400"),dict(width=3840,height=2160,start_time="0",duration="5400"),5404)
        with self.assertRaisesRegex(ValueError,"PTS"): q.measure(f,cfg,lambda _:streams)
        with self.assertRaisesRegex(ValueError,"master"): q.final_review(self.d,cfg,self.d,{}, {})
        with self.assertRaises(ValueError): h.master(self.d,cfg)

    def test_same_length_and_gaps(self):
        r=dict(line="A",scene="S1",speaker="x",text="GenMax",gap_ms="0")
        self.table("dialogue",[r])
        with contextlib.redirect_stdout(io.StringIO()):
            h.export(self.d)
            txt=next(self.d.glob("handoff/genmax/*/*.txt"))
            txt.write_text("edited")
            with self.assertRaisesRegex(ValueError,"không ghi đè"): h.export(self.d)
            self.assertEqual(txt.read_text(),"edited")
            for byte,gap in [(0,0),(0,5000),(1,5000)]:
                self.table("dialogue",[dict(r,gap_ms=str(gap))])
                with wave.open(str(self.d/"inbox/genmax"/(txt.stem+".wav")),"wb") as w:
                    w.setparams((1,2,48000,0,"NONE","NONE"))
                    w.writeframes(bytes([byte])*96000)
                self.assertEqual(h.audit(self.d,{"stock":False})[0]["next_ms"],1000+gap)
        self.assertEqual(len(list(self.d.glob("artifacts/speech-*.csv"))),3)

    def test_stock_and_license(self):
        for u in ["https://envato.com/stock-video","https://artgrid.io/browse/all",
                  "https://storyblocks.com:9443/item","https://envato.com/foo?token=1","https://artgrid.io/%73earch/a"]:
            with self.assertRaises(ValueError): h.valid_url(u)
        s=dict(asset_id="A",file="A.mp4",url="https://artgrid.io/clip/example",provider="artgrid",
               query="example",shot="Q1",match_note="example",checked_on="2025-01-01",preview_in="0",preview_out="7")
        self.table("sources",[s])
        with self.assertRaises(ValueError): h.stock(self.d)
        self.table("shots",[dict(shot="Q1",asset_id="A")])
        (self.d/"inbox/stock/A.mp4").write_bytes(b"a")
        self.table("rights",[dict(asset_id="A",file="A.mp4",origin=s["url"],review="OK",license_record="proof")])
        (self.d/"inbox/licenses/proof").touch()
        with patch.object(h,"probe",return_value=(None,dict(width=3840,height=2160),8)):
            with self.assertRaisesRegex(ValueError,"hồ sơ quyền"): h.audit(self.d,p.SLOTS["w01"])
        self.table("sources",[dict(s,file="A.png")])
        with self.assertRaisesRegex(ValueError,"footage"): h.audit(self.d,p.SLOTS["w01"])

    def test_supply(self):
        self.assertEqual(coverage.union([(10,30),(0,15),(2,10),(30,40)]),40)
        with self.assertRaises(ValueError): coverage.screen(self.d)
        req=[dict(need=f"Q{i}",chapter="C1",priority="must",seconds="5",provider="envato",item_id=str(i),
                  url=f"https://envato.com/item-{i}",backup_url=f"https://artgrid.io/other-{i}",
                  origin_group=str(i),in_ms="0",out_ms="6000",species="x",region="y",season="z",behaviour="a",
                  evidence="fixture",review="OK",minutes="1") for i in range(20)]
        self.table("supply",req)
        self.assertEqual(len(coverage.screen(self.d,True)),20)
        req[-1]["origin_group"]="0"
        self.table("supply",req)
        with self.assertRaisesRegex(ValueError,"1,2"): coverage.screen(self.d,True)

    def test_locks_capacity_and_expiry(self):
        with ws.writer(self.d):
            with self.assertRaises(ValueError):
                with ws.writer(self.d): pass
        with self.assertRaises(ValueError): ws.capacity(p.CFG,dict(media=str(self.d),kind="w"),1e10)
        with patch.object(p,"PROJECTS",self.root):
            with self.assertRaises(ValueError): p.qualify("jp01","episode")
        with self.assertRaises(ValueError): ws.settings(p.CFG,"jp01","benchmark",self.root)

    def test_srt(self):
        f=self.d/"publish/final.srt"
        f.write_text("1\n00:00:00,200 --> 00:00:01,000\nabc")
        q.captions(f,1)
        with self.assertRaises(ValueError): q.captions(f,.8)

if __name__=="__main__": unittest.main()
