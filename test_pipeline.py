import unittest,tempfile,subprocess,json,wave,io,contextlib
from pathlib import Path
import pipeline as p
from unittest.mock import patch
from orchestrator import handoff as h
from orchestrator.youtube import duration
from orchestrator.chapters import markers
from orchestrator.style import describe,source_overlaps

class PipelineTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.orig=p.PROJECTS
        p.PROJECTS=Path(tmp.name)/"projects"
        self.addCleanup(setattr,p,"PROJECTS",self.orig)
        settings=p.ws.settings
        def sandbox(cfg,name,scope,projects):
            d,contract=settings(cfg,name,scope,projects)
            if contract["kind"]=="w": contract["media"]=str(projects.parent/"test-media"/name/scope)
            return d,contract
        mock=patch.object(p.ws,"settings",side_effect=sandbox)
        mock.start()
        self.addCleanup(mock.stop)
        self.d=p.PROJECTS/"jp01"
        self.buf=io.StringIO()
        with contextlib.redirect_stdout(self.buf): p.scaffold()

    def write(self,name,**values):
        path=self.d/"artifacts"/(name+".csv")
        data=h.csvdata(h.SCHEMAS["artifacts/"+name+".csv"].split(","),[values])
        path.write_text(data,encoding="utf-8",newline="")

    def test_resume(self):
        f=self.d/"artifacts/dialogue.csv"
        f.write_text("kept",encoding="utf-8")
        p.scaffold()
        self.assertEqual(f.read_text(encoding="utf-8"),"kept")
        self.assertFalse((self.d/"project.json").exists())
        self.assertFalse((self.d/"edit/lemo").exists())
        self.assertTrue((p.PROJECTS/"d01/edit/lemo").is_dir())

    def test_manual_voice(self):
        r=dict(line="S01-L01",scene="S01",speaker="X",text="1",reading="いち",gap_ms="200")
        self.write("dialogue",**r)
        h.export(self.d)
        f=next((self.d/"handoff/genmax").glob("*/*.txt"))
        self.assertEqual(f.read_text(encoding="utf-8"),r["reading"])
        with self.assertRaises(ValueError): h.audit(self.d,p.SLOTS["jp01"])
        with wave.open(str(self.d/"inbox/genmax"/(f.stem+".wav")),"wb") as w:
            w.setparams((1,2,48000,0,"NONE","NONE"))
            w.writeframes(bytes(96000))
        h.audit(self.d,p.SLOTS["jp01"])
        self.assertIn(",0,1000,",next((self.d/"artifacts").glob("speech-*.csv")).read_text(encoding="utf-8-sig"))
        r.update(reading="に")
        self.write("dialogue",**r)
        with self.assertRaises(ValueError): h.audit(self.d,p.SLOTS["jp01"])

    def test_sources(self):
        data=dict(asset_id="A01",shot="Q01",provider="Envato",query="test",url="https://elements.envato.com/item-test",
                  match_note="test",checked_on="2025-01-01",preview_in="0",preview_out="3",file="A01.mov")
        self.write("shots",shot="Q01",asset_id="A01")
        self.write("sources",**data)
        h.export(self.d)
        self.assertTrue(next((self.d/"handoff/stock").glob("*/download.csv")).is_file())
        with self.assertRaisesRegex(ValueError,"A01.mov"): h.audit(self.d,p.SLOTS["w01"])
        for url in ["https://envato.com.example.org/item","https://storyblocks.com/item","https://envato.com/search?q=bird"]:
            self.write("sources",**dict(data,url=url))
            with self.assertRaises(ValueError): h.stock(self.d)
        with self.assertRaises(ValueError): h.local(self.d,"../test")

    def test_real_openmontage(self):
        for name in ("jp01","w01","d01"):
            p.om(name,"start","TEST")
            self.assertTrue((p.PROJECTS/name/"project.json").is_file())
        self.d=p.PROJECTS/"d01"
        fixture=dict(version="1.0",title="TEST",hook="TEST",key_points=["TEST"],tone="TEST",style="TEST",
                     target_platform="youtube",target_duration_seconds=960)
        (self.d/"artifacts/test.json").write_text(json.dumps(fixture),encoding="utf-8")
        note={"stage":"idea","status":"awaiting_human","files":{"brief":"artifacts/test.json"}}
        state=p.om("d01","checkpoint",note=json.dumps(note))
        file=self.d/"checkpoint_idea.json"
        self.assertEqual(json.loads(file.read_text(encoding="utf-8"))["status"],"awaiting_human")
        for value in ("pending","rejected","fixture only",True,{"decision":"approved"}):
            note.update(status="completed",approval=value)
            with self.assertRaises(ValueError): p.om("d01","checkpoint",note=json.dumps(note))
        note["approval"]=dict(decision="approved",by="owner",ref="TEST-ONLY-0001",
                              scope=state["review"]["scope"],version=state["review"]["revision"],budget_usd=0)
        p.om("d01","checkpoint",note=json.dumps(note))
        self.assertEqual(json.loads(file.read_text(encoding="utf-8"))["status"],"completed")
        self.assertEqual(p.om("d01","plan")["next"],"script")
        (self.d/"artifacts/test.json").write_text("{}",encoding="utf-8")
        self.assertEqual(p.om("d01","plan")["next"],"idea")

    def test_video_data(self):
        self.assertEqual(duration("PT2H1M2S"),7262)
        self.assertEqual(duration("PT10M"),600)
        self.assertEqual(duration("P0D"),0)

    def test_markers(self):
        self.assertEqual(markers("0:00 Open\n1:37 A\n1:06:32 B\n15:99 invalid",4200),[0,97,3992])
        self.assertEqual(markers("0:00 A\n1:00 B\n0:30 C",100),[])
        self.assertEqual(markers("2025;15:04181\n1:20 Reference\n2:20 Note",200),[])

    def test_wildlife_lessons(self):
        import csv
        from orchestrator.style import lessons
        research=p.ROOT/"research/styles"
        with (research/"measures.csv").open(encoding="utf-8-sig") as f:
            lengths={r["id"]:float(r["seconds"]) for r in csv.DictReader(f)}
        for kind,scope in (("w","benchmark"),("d","pilot")):
            cards=lessons(kind)
            self.assertTrue({"distance","pursuit","release","angle","scale"} <= cards.keys())
            for key,item in cards.items():
                ref,lo,hi=item["sample"]
                self.assertTrue(0<=lo<hi<=lengths[ref])
                out=io.StringIO()
                with patch("sys.argv",["pipeline.py","style",kind+"01","--scope",scope,"--lesson",key]),contextlib.redirect_stdout(out):
                    p.main()
                for field in ("picture","sound",kind,"review"):
                    self.assertTrue(item[field] and item[field] in out.getvalue())
                self.assertEqual("CapCut" in out.getvalue(),kind=="w")
                self.assertNotIn("Mẫu MP4",out.getvalue())
        for kind,key in (("d","region"),("w","axis"),("w","evidence"),("jp","scale"),("w","invalid")):
            with self.assertRaises(ValueError):
                describe(self.d,kind,key)
        self.assertFalse(list(p.PROJECTS.rglob("project.json")))

    def test_style_empty(self):
        for kind in ("w","d","jp"):
            with contextlib.redirect_stdout(self.buf):
                describe(p.PROJECTS/(kind+"01"),kind)
        self.assertEqual(self.buf.getvalue().count("Chưa có shot"),3)
        self.assertFalse(list(p.PROJECTS.rglob("project.json")))

    def test_style_plan(self):
        path=self.d/"artifacts/shots.csv"
        data=[dict(chapter="CH1",shot=f"S{i}",duration_ms="4500",asset_id="IMG01") for i in range(5)]
        path.write_text(h.csvdata(h.SCHEMAS["artifacts/shots.csv"].split(","),data),encoding="utf-8",newline="")
        before=path.read_bytes()
        with contextlib.redirect_stdout(self.buf): describe(self.d,"jp")
        self.assertIn("5 shot đều",self.buf.getvalue())
        self.assertIn("cùng nguồn IMG01",self.buf.getvalue())
        self.assertEqual(before,path.read_bytes())

    def test_source_intervals(self):
        frames=[dict(asset_id=key,shot=str(i),source_in_ms=t,duration_ms="5000",chapter=str(i))
                for i,(key,t) in enumerate([("A","0"),("B","0"),("A","5000"),("A",""),("A","4000")])]
        self.assertEqual(list(source_overlaps(frames)),[("A","0","4",1000),("A","2","4",4000)])

    def test_style_evidence(self):
        import csv
        research=p.ROOT/"research/styles"
        book=json.loads((p.ROOT/"orchestrator/styles.json").read_text(encoding="utf-8"))
        notes=json.loads((research/"watch.json").read_text(encoding="utf-8"))
        with (research/"measures.csv").open(encoding="utf-8-sig") as f:
            data={row["id"]:row for row in csv.DictReader(f)}
        self.assertEqual(set(data),set(notes))
        for kind in ("w","jp","d"):
            self.assertEqual(set(book[kind]["local"]),{key for key,item in notes.items() if item["group"]==kind.upper()})
        for key,row in data.items():
            seconds=float(row["seconds"])
            self.assertLess(abs(int(row["frames"])/6-seconds),.25)
            self.assertTrue(all(0<=at<seconds for at,_ in notes[key]["cues"]))
            self.assertLessEqual(float(row["q25"]),float(row["median"]))
            self.assertLessEqual(float(row["median"]),float(row["q75"]))

if __name__=="__main__": unittest.main()
