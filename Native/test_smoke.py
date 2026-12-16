"""Offline tests for the smoke judge only. Fixtures cannot certify an Unreal run."""
from configparser import ConfigParser
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import pose_alignment
from proxy_trial import alternate
import reversals
from markers import focused_strip
from court_load import follow_changes, camera_groups, authority_floor, push_windows, counter_outcomes, incoming_outcomes, contact_outcomes, gap_motion, gap_summary, crowding, buffered_sweeps, sweep_alignment, continuity_by_fps, continuity_reference, check_finishes, finish_events, Court, burst_report, shared_gaps, sweep_response, film_counts, paired_motion, frame_delivery, delivery_by_fps, life_times, slowest_window, model_motion, frame_overlap, delivery_by_origin, dawn_reports, status_reports, proximity, eye_motion, rendered_timing, displacement, move_cadence, pacing_reports, recap_reports, seated, streams
from follow import camera_rates, errors as follow_errors, measure as follow_measure
from fan_compare import matching_events
from capture import check_fan_arm, check_play_cass, check_cass, check_support_kit, check_lineup, check_hero_menu, check_weave, interrupted_miss, check_sera, counter_results, escort_results, check_dawn_arc, decision_timing, guard_contests, veil_boundary, crossfire_results, defense_results, corner_results, sun_floor_regions, capture_status, interrupted_contact, check_plant, plant_motion, check_steps, check_stride, verify_movie, observed_sweeps, sweep_events, arrow_tilt, wave_entries, check_return, check_round, check_controls, check_face, check_dawn, check_seal, approach_stats, audio_stats, check_livery
from shuttle import check_directions, check_support, support_motion
from footwork import cloth_motion, measure as footwork, contact as ground_contact
from archive import verify_extraction
from online_round import check_results
from insights import peak_scopes, summarize
from lighting import tones
from sightline import difference
import zipfile
from smoke import pacing_failures, remote_updates, wave_returns, correction_stats, motion_metrics, movement_warnings, tick_report, Sample, Session, progressed, replicated


HOST = Sample.parse("1,1,1,-1,5,5,4,5,7,3,0,4.2,13")
FIRST = Sample.parse("0,0,1,0,5,5,4,5,7,0,0,3.9,12.8")


class SmokeJudge(unittest.TestCase):
    def test_authority_floor(self):
        self.assertEqual(authority_floor([i/60 for i in range(121)])["overOneSecond"],0)
        stable = [i/64 for i in range(257)]
        self.assertEqual(authority_floor(stable)["slowestHz"],64)
        # One hitch hides inside a passing whole-run average.
        delayed = [t+.1*(i>=90) for i,t in enumerate(stable)]
        self.assertGreater(256/delayed[-1],60)
        floor = authority_floor(delayed)
        self.assertEqual((floor["windows"],floor["overOneSecond"]),(197,60))
        self.assertAlmostEqual(floor["worstMs"],1037.5)
        for bad in (stable[:60],stable+[4],stable+[float("nan")]):
            with self.assertRaises(ValueError):
                authority_floor(bad)

    def test_owner_push_windows(self):
        observed = "Court push received 7 12.500000\nCourt push frame 7 12.500000 12\n"
        predicted = observed+"Court push motion 7 12.500000 11 0.020000\n"
        rows = [f"{i},0,0,0,0,0,46,0,0,0" for i in range(50)]
        rows[5] = "5,0,0,0,0,0,46,35,0,0"
        rows[12] = "12,30,0,0,19,0,46,30,0,0"
        rows[17] = "17,0,0,0,0,0,46,1500,0,0"
        del rows[22]
        window, = push_windows(predicted,7,rows,60)
        self.assertEqual(window["planarTravelCm"],0.)
        self.assertEqual((window["peakCm"],window["rawPeakCm"],window["over10"]),(1500,1500,3))
        self.assertEqual((window["missing"],window["discontinuities"],window["age"]),(2,1,.02))
        self.assertIsNone(push_windows(observed,7,rows,60,True)[0]["age"])
        for broken in (predicted.replace("motion 7","motion 6"), predicted.replace("0.020000","0.42"),
                       observed.splitlines()[0], predicted+predicted):
            with self.assertRaises(ValueError):
                push_windows(broken,7,rows,60)
        with self.assertRaises(ValueError):
            push_windows(predicted,7,rows,60,True)

    def test_counter_delivery(self):
        server = "Court push pair 4 7 12.50\n"
        sender = "Court push sent 4 12.50\n"
        receiver = "Court push received 7 12.50\n"
        self.assertEqual(counter_outcomes(server,{4:sender,7:receiver})["pairs"],1)
        for logs in [{4:sender,7:""},{4:sender+sender,7:receiver},
                     {4:receiver,7:sender},{4:sender,7:receiver.replace("12.50","12.55")}]:
            with self.assertRaises(ValueError):
                counter_outcomes(server,logs)

    def test_counter_capture(self):
        rows = ["Counter proof "+r for r in (
            "0 48 565 310.25 320 1 1 0", "0 56 565 310.25 281 1 1 0", "0 88 565 310.25 281 1 1 0",
            "1 48 565 310.25 320 1 1 0", "1 56 565 310.25 310.25 0 1 0", "1 88 565 310.25 310.25 0 1 0",
            "2 48 565 310.25 320 1 1 0", "2 56 587 310.25 281 0 1 0", "2 88 725 310.25 281 0 2 5")]
        trace = "\n".join(rows)
        self.assertEqual(counter_results(trace),(160,5))
        for bad in [trace[:-len(rows[-1])],trace.replace("725","710"),trace.replace("0 2 5","0 2 0"),
                    trace.replace("281 1 1","281 0 1"),trace.replace("1 88 565","1 88 610")]:
            with self.assertRaises(ValueError):
                counter_results(bad)

    def test_escort_contacts(self):
        text = "\n".join("Escort contact "+r for r in (
            "35 39 39 0 0 2","85 9.75 9.75 1 1 2","135 9.75 39 0 0 2",
            "185 39 39 0 0 2","235 39 39 0 0 2","285 5 9.75 1 1 2"))
        self.assertEqual(escort_results(text),[39,9.75,39,39,39,9.75])
        for invalid in (text.replace("285 5 9.75","285 5 39"),text.replace("1 1 2","1 0 2"),
                        text.replace("135 9.75 39","135 9.75 9.75"),text+text):
            with self.assertRaises(ValueError):
                escort_results(invalid)

    def test_dawn_arc_projection(self):
        carried = "Dawn Arc attached owner 0 scale 1.000\n"
        held = "Dawn Arc attached owner 1 scale 0.480\n"
        check_dawn_arc(carried*10+held)
        for text in (carried*9+held,carried*10,carried*10+held*2,carried*10+held.replace("480","350")):
            with self.assertRaises(ValueError):
                check_dawn_arc(text)

    def test_trial_position(self):
        row = ["1,0,0,4,2,310,0"]
        base = ["1,1,-1"]
        self.assertEqual(alternate(row,base,["1,-2,0"]), ["1.0,0.0,0.0,1.0,3.0,310.0,0.0"])
        for trial in ([],["1,2,.1"],["1,nan,0"],["2,1,0"]):
            with self.assertRaises(ValueError):
                alternate(row,base,trial)
        with self.assertRaises(ValueError):
            alternate(["1,0,0,20,0,310,0"],["1,0,0"],["1,1,0"])

    def test_reversal_response(self):
        # New direction is negative Y. On the crossing frame the model
        # still moves one cm forward while the unadjusted mesh responds.
        rows = [f"{i/64},0,0,0,{y},0,{v}" for i,(y,v) in enumerate(
            [(0,300),(1,50),(2,-110),(0,-220),(-2,-250),(-5,-300),(-8,-300),(-12,-300)])]
        shifts = [f"{i/64},0,{1.5 if i==2 else 0}" for i in range(len(rows))]
        events = reversals.reversals(rows,shifts)
        self.assertEqual(len(events),1)
        result = reversals.summary(events)
        self.assertEqual(result["medianTransitionMs"],46.875)
        self.assertEqual(result["shown"]["p95Ms"],15.625)
        self.assertEqual(result["shown"]["worstBackCm"],1.)
        self.assertEqual(result["reference"]["p95Ms"],0.)
        self.assertEqual(result["reference"]["worstBackCm"],0.)
        wobble = rows.copy()
        wobble[5] = wobble[5].replace(",-5,",",-1,")
        self.assertEqual(reversals.reversals(wobble,shifts)[0]["reference"]["backCm"],1.)
        self.assertFalse(reversals.reversals(rows[:-1]))
        self.assertFalse(reversals.reversals([rows[0].replace("0,300","300,0")]+rows[1:]))
        self.assertFalse(reversals.reversals([rows[0].replace(",0,0,",",80,0,",1)]+rows[1:]))
        with self.assertRaises(ValueError):
            reversals.reversals(rows,shifts[:-1])
        with self.assertRaises(ValueError):
            reversals.reversals(rows,shifts[::-1])

    def test_contact_route(self):
        def record(gap,side):
            rows=["Court blocker 0 290 0"]
            for i in range(181):
                x=min(i*4,290-gap)-max(0,i-120)*3.2
                y=min(max(i-78,0),36)*side
                rows.append(f"Court footwork {i+1} {1/60} {int(78<=i<120)} {int(21<=i<93)} "
                            f"0 {x} {y} 98 0 0 0 0")
            return "\n".join(rows)
        self.assertEqual(ground_contact(record(135,4),60,False,True)["slideCm"],60)
        self.assertEqual(ground_contact(record(84,4),60,False,False)["closestCm"],84)
        for bad in (record(84,4),record(135,0),record(135,4).replace("blocker 0","blocker 1")):
            with self.assertRaises(ValueError):
                ground_contact(bad,60,False,True)

    def test_cloth_motion(self):
        trace=[]
        for n in range(301):
            y=-8 if 24<=n<36 else 9 if 48<=n<60 else 0
            x=-21 if 138<=n<149 else -9
            trace.append(f"Court cloth {n+1} {x} {y} -37")
        text="\n".join(trace)
        self.assertEqual(cloth_motion(text,60)["rightY"],-8)
        for old,new in [("-21","-9"),("-8","8"),("-37","-80"),("cloth 3 ","cloth 4 ")]:
            with self.assertRaises(ValueError):
                cloth_motion(text.replace(old,new),60)

    def test_footwork(self):
        trace = []
        for n in range(181):
            side = int(12<=n<36)-int(36<=n<60)
            vy = 340*(int(16<=n<40)-int(40<=n<65))
            air = int(97<=n<148)
            trace.append(f"Court footwork {n+1} {1/60} {side} {int(78<=n<159)} {int(96<=n<101)} "
                         f"0 0 {98+90*air} 0 {vy} 0 {air}")
        text = "\n".join(trace)
        self.assertEqual(footwork(text,60)["airtimeMs"],850)
        chase = trace.copy()
        for n in range(181,301):
            x = -5*(n-180) if n<=222 else 5*(min(n-222,42)-42)
            chase.append(f"Court footwork {n+1} {1/60} 0 0 0 {x} 0 98 0 0 0 0")
        film = "\n".join(chase)
        self.assertEqual(footwork(film,60,True)["airtimeMs"],850)
        with self.assertRaisesRegex(ValueError,"retreat"):
            footwork(film.replace(" -210 "," 0 "),60,True)
        for bad in (text[:-100],text.replace(" 340 "," 425 "),text.replace(" 188 "," 98 "),
                    text.replace("footwork 12 ","footwork 13 ")):
            with self.assertRaises(ValueError):
                footwork(bad,60)

    def test_crowding(self):
        def point(side,x,hp=320,t=1):
            return [f"{t},{side},{x},0,96,0,0,0,{hp}"]
        data={1:point(0,0),2:point(0,-110),3:point(1,92),4:point(1,100,0)}
        result=crowding(data)
        self.assertEqual(result["rival"]["under105"],2)
        self.assertEqual(result["rival"]["within310"],3)
        self.assertEqual(result["ally"]["under130"],2)
        data[2]=point(0,-110,t=2)
        with self.assertRaises(ValueError):
            crowding(data)

    def test_focus_bar(self):
        color, gap = bytes([255,121,89]),bytes(3)
        full = color*17+(gap+color*16)*3
        self.assertEqual(focused_strip(full*6,68,6),(34,0))
        for invalid in (color*68*6,(full*6)[:-1],(full+full)*6):
            with self.assertRaises(ValueError):
                focused_strip(invalid,len(invalid)//18,6)

    def test_smoothing_switches(self):
        session = Court.__new__(Court)
        self.assertTrue(session.uses_continuity("seat9"))
        self.assertEqual(session.smoothing_args("seat9"),[])
        session.legacy_window = True
        self.assertEqual(session.smoothing_args("seat1"),["-CourtContinuity"])
        session.legacy_window = session.continuity = False
        self.assertEqual(session.smoothing_args("seat1"),["-CourtBaseline"])
        session.split_continuity = "first"
        self.assertEqual(session.smoothing_args("seat1"),["-CourtContinuity","-CourtShortWindow"])
        self.assertEqual(session.smoothing_args("seat2"),["-CourtBaseline"])
        self.assertEqual(session.smoothing_args("server"),[])

    def test_pose_alignment(self):
        ticks = [1.,1.015,1.030,1.130]
        host = pose_alignment.samples(ticks,["0,0,0,3,4,340","1,0,0,0,0,340","2,0,0,5,5,340"])
        points = ["0.99,0,0,90,0,340,0", "1.014,1,2,0,0,340,0",
                  "1.015,1,2,0,2,340,0", "1.021,0,0,100,0,0,0",
                  "1.101,0,0,100,0,340,0", "1.130,0,0,100,0,340,0"]
        self.assertEqual(pose_alignment.distance(ticks,host,points),
                         dict(frames=2,median=3.5,p95=5.,p99=5.))
        with self.assertRaises(ValueError):
            pose_alignment.distance(ticks,host,points[:1])
        with self.assertRaises(ValueError):
            pose_alignment.samples(ticks,["0,0,0,3,4,340"]*2)

    def test_buffered_sweeps(self):
        row = "Court buffered 5 1.000 1.012 1.012"
        self.assertAlmostEqual(buffered_sweeps(row,{5})["maxAfterReadyMs"],12)
        for bad in ("",row+"\n"+row,row.replace("1.000","1.014"),
                    row.replace("1.000","0.940"),row[:-1]+"1",row.replace("5 ","6 ")):
            with self.assertRaises(ValueError):
                buffered_sweeps(bad,{5})

    def test_sweep_alignment(self):
        host = "Court verdict 1 1 10.05 swing 1 2\nCourt verdict 1 2 10.85 down 0\n"
        log = "Court tap 1 1 10 1 2,1,1,0,1,0 3,1,1,0,0,1\nCourt tap 1 2 10.8 1 2,0,1,0,0,0 3,1,1,1,1,1\n"
        def compare(a,b):
            return sweep_alignment(a,{1:b},{1:0,2:1,3:1},2)
        blocked = host.replace("swing 1 2","blocked 0")
        later = "Court deferred 1 1 10.09 1 2\n"
        delayed = compare(blocked+later,log)
        self.assertEqual(delayed["deferred"],1)
        self.assertAlmostEqual(delayed["maxDeferredMs"],40.)
        self.assertAlmostEqual(delayed["medianInputMs"],50.)
        for bad in (host+later,blocked+later*2,blocked+later.replace("10.09","10.04"),
                    blocked+later.replace("1 2","2 2")):
            with self.assertRaises(ValueError):
                compare(bad,log)
        recovered = "Court recovered 1 1 2 0.060 24\n"
        self.assertEqual(compare(host+recovered,log)["history"],dict(added=1,shown=0,liveExact=0))
        shown = log.replace("2,1,1,0,1,0","2,1,1,0,1,1").replace("3,1,1,0,0,1","3,1,1,0,0,0")
        self.assertEqual(compare(host+recovered,shown)["history"],dict(added=1,shown=1,liveExact=0))
        for bad in (recovered*2,recovered.replace("24","25"),recovered.replace(".060",".061"),
                    recovered.replace("1 1 2","1 1 3")):
            with self.assertRaises(ValueError):
                compare(host+bad,log)
        r = compare(host,log)
        self.assertEqual(r["paths"]["shown"],dict(matches=0,missing=1,extra=1,exactSwings=0))
        self.assertEqual(r["paths"]["reference"]["matches"],1)
        dual = compare(host,"\n".join(" ".join(s+(",1" if s.startswith("2,") else ",0") if "," in s else s
                                             for s in row.split()) for row in log.splitlines()))
        self.assertEqual(dual["eyeFlips"],2)
        self.assertEqual(dual["paths"]["eye23"]["exactSwings"],1)
        self.assertEqual((r["poseFlips"],r["down"],r["aliveDisagreement"]),(2,1,1))
        self.assertAlmostEqual(r["medianInputMs"],50)
        late = compare(host.replace("10.05","10.32"),log)
        self.assertAlmostEqual(late["p99InputMs"],320)
        self.assertAlmostEqual(late["p95InputMs"],320)
        self.assertEqual((late["over100Ms"],late["over200Ms"]),(1,1))
        for bad in (host*2,host.replace("1 2\n","2 2\n"),host.replace("10.05","9.9"),
                    host.replace("1 2\n","1 1\n"),host+"Court repeated tap",host.splitlines()[0]):
            with self.assertRaises(ValueError):
                compare(bad,log)
        for bad in (log*2,log.replace("3,1","2,1"),log.replace("1 1 10","2 1 10"),log.replace(",1,",",3,")):
            with self.assertRaises(ValueError):
                compare(host,bad)

    def test_finish_audience(self):
        own = "Court finish 8 1 9.125 2\n"
        other = "Court finish 3 0 8.9 1\n"
        host = finish_events(own.replace("8 1","8 0")+other)
        self.assertEqual(check_finishes(host,own,8),2)
        for log in ("", own*2, own+other, own.replace("125","126"), own.replace(" 2"," 1"),
                    own.replace("8 1","8 0"), own+other.replace("3 0","3 1")):
            with self.assertRaises(ValueError):
                check_finishes(host,log,8)

    def test_shared_gaps(self):
        long = [1,1.08]
        short = [1,1.03,1.03,1.06,1.08]
        gaps = shared_gaps({(1,2):long,(3,2):long,(1,4):short,(3,4):[-1,1.08]})
        self.assertEqual(gaps["probes"],2)
        self.assertEqual(gaps["sameOrigin"],dict(moving=2,long=2,fraction=1))
        for name in ("sameObserver","neither"):
            self.assertEqual(gaps[name],dict(moving=1,long=0,fraction=0))
        flat = shared_gaps({(1,2):short,(1,3):short})
        self.assertEqual(flat["probes"],0)
        self.assertIsNone(flat["sameObserver"]["fraction"])
        for bad in ([1.1,1], [1,float("nan")], [2,2.08], [0,1.08]):
            with self.assertRaises(ValueError):
                shared_gaps({(1,2):long,(1,3):bad})

    def test_plant_motion(self):
        good = "".join(f"Court plant {i+1} {foot} {12 if i<30 else 18} {i} 0 {i-i%3} 0 0 12 0\n"
                       for i in range(60) for foot in (0,1))
        stats = plant_motion(good)
        self.assertEqual(stats["low"]["count"],58)
        self.assertEqual(stats["other"]["count"],60)
        self.assertEqual(stats["maxShiftCm"],2)
        self.assertEqual(stats["low"]["before"]["mean"],1)
        self.assertEqual(stats["low"]["after"]["max"],3)
        check_plant(stats)
        stats["other"]["after"]["max"] = 32
        with self.assertRaises(ValueError):
            check_plant(stats)
        stats["other"]["after"]["max"] = 3
        stats["low"]["after"]["mean"] = 1
        with self.assertRaises(ValueError):
            check_plant(stats)
        for bad in ("",good+good,good.replace("0 12 0\n","0 6 0\n",1),
                    good.replace("0 12 0\n","0 12 nan\n",1),good.replace(" 18 "," 10 ")):
            with self.assertRaises(ValueError):
                plant_motion(bad)

    def test_insights_alignment(self):
        events = [("Fracture_HostSample","GameThread",n,n+.0001) for n in (1.,1.016,1.05)]
        events.extend(("Fracture_"+name,"GameThread",1.02,1.025)
                      for name in ("Pawn","Movement","Dominion"))
        events.append(("Fracture_WriteSample","Worker",1.02,1.04))
        stats = summarize(events,[21.,21.016,21.05],True)
        self.assertAlmostEqual(stats["peakMs"],34)
        self.assertAlmostEqual(stats["scopes"]["Fracture_WriteSample"]["maxMs"],20)
        self.assertEqual(stats["gameThreadWrites"],0)
        peak = peak_scopes(events+[("Frame","GameThread",1.,1.10)],stats["traceWindow"])
        self.assertAlmostEqual(peak["Frame"],34)
        self.assertNotIn("Fracture_WriteSample",peak)
        for bad in ([1.,1.016],[1.,1.016,1.06],[1.,1.,1.05]):
            with self.assertRaises(ValueError):
                summarize(events,bad,True)
        with self.assertRaises(ValueError):
            peak_scopes(events,stats["traceWindow"])

    def test_lighting_tones(self):
        self.assertEqual(tones(bytes([0,0,0,255,255,255])),
                         dict(mean=127.5,whitePct=50,blackPct=50))
        self.assertEqual(tones(bytes([255,0,0]))["whitePct"],0)
        for invalid in (b"",b"ab"):
            with self.assertRaises(ValueError):
                tones(invalid)

    def test_support_motion(self):
        rows=[]
        for frame in range(60):
            for foot in (0,1):
                down=int(frame//30==foot)
                x=frame*.25
                z=10 if down else 22
                rows.append(f"Court plant {frame} {foot} {z} 0 0 {x} 2 0 14 0")
                rows.append(f"Court support {frame} {foot} {down} {x} 2 {z}")
        text="\n".join(rows)
        summary=support_motion(text)
        self.assertEqual(summary["intervals"],[29,29])
        self.assertEqual(summary["peak"],.25)
        check_support(summary)
        with self.assertRaisesRegex(ValueError,"Loaded ankle"):
            check_support(support_motion(text.replace(" 3.0 2 "," 5.0 2 ")))
        for bad in ("",text.replace("support 12 0 1 3.0","support 12 0 1 3.1"),
                    text.replace("support 1 1 0","support 1 1 1"),text+"\n"+rows[-1]):
            with self.assertRaises(ValueError):
                support_motion(bad)

    def test_support_directions(self):
        rows=[]
        for frame in range(120):
            for foot in (0,1):
                ground=int(frame%20//10==foot)
                z=10 if ground else 22
                rows.append(f"Court plant {frame} {foot} {z} 0 0 2 2 0 14 0")
                rows.append(f"Court support {frame} {foot} {ground} 2 2 {z} {frame//40}")
        text="\n".join(rows)
        check_directions(support_motion(text),True)
        for bad in (text.replace(" 10 2\n"," 10 3\n"),text.replace(" 22 1\n"," 22 7\n"),
                    text.replace(" 10 0\n"," 10 1\n")):
            with self.assertRaises(ValueError):
                check_directions(support_motion(bad),True)

    def test_sera(self):
        rows=[]
        for t in (0,1):
            rows.extend([f"Court Sera seat {t} 4",f"Court pulse 2 {t} {1-t} 0 320 303 320 800",
                         f"Court pulse 2.25 {t} {t} 1 100 136.8 320 320",
                         f"Court sanctuary {t} 0 0.767 399"])
        text="\n".join(rows)
        self.assertEqual(check_sera(text)["heal",1],1)
        owner=text+"\nSera first person prism ready\n"+"".join(f"Court cue {n} local 1\n" for n in (14,15,16))
        self.assertEqual(check_sera(owner,0)["hit",0],1)
        for broken in (owner.replace("local 1","local 0"),owner+"Court cue 16 local 1",
                       owner.replace("prism ready","missing"),owner+"Vael first person equipment ready",
                       owner.replace("1 100 136.8 320","1 320 320 320",1)):
            with self.assertRaises(ValueError):
                check_sera(broken,0)
        for bad in ("",text.replace("136.8","132"),text.replace("303","281"),
                    text.replace("399","401"),text.replace("2.25","2.1"),text.replace("800","2201")):
            with self.assertRaises(ValueError):
                check_sera(bad)

    def test_steps(self):
        good = "".join(f"Court step {f} {r} {x} {x*f} {x*r} 12 0.1 0.001\n"
                       for f,r in ((-1,0),(0,1),(0,-1)) for x in (10,-10))*25
        self.assertEqual(check_steps(good)["samples"],150)
        for bad in ("",good.replace("12 ","0 ",1),good.replace("0.1 ","nan ",1),
                    good.replace("10 -10 0","10 10 0",1),good.replace("10 0 10","10 0 -10",1),
                    good.replace("0.001","0.5",1)):
            with self.assertRaises(ValueError):
                check_steps(bad)

    def test_stride(self):
        good = "".join(f"Court stride 7 {i/30} 0.42\n" for i in range(16))
        self.assertEqual(check_stride(good)["changed"],16)
        for bad in ("",good.replace("stride 7","stride 6",1),good.replace("0.42","0.01"),
                    good.replace("0.42","nan",1),"Court stride 7 0.02 0.3\n"*30):
            with self.assertRaises(ValueError):
                check_stride(bad)

    def test_burst_timing(self):
        row = "Court burst 2 120 8 6 1 90.0 16.1\n"
        stats = burst_report(row+"Court burst 3 60 0 0 0 0 0\n",{2,3})
        self.assertEqual((stats["nextFrame"],stats["held"],stats["cancelled"]),(6,8,1))
        self.assertAlmostEqual(stats["meanAddedMs"],.5)
        self.assertAlmostEqual(stats["meanHeldMs"],11.25)
        self.assertIsNone(burst_report("Court burst 3 60 0 0 0 0 0",{3})["meanHeldMs"])
        for bad in ("",row*2,row.replace("8 6","8 9"),row.replace("16.1","1.0"),row.replace("90.0","nan")):
            with self.assertRaises(ValueError):
                burst_report(bad,{2})

    def test_visible_gap_motion(self):
        from collections import defaultdict
        bins = defaultdict(list)
        ticks = [1,1.08,1.08,1.10,-1.12,1.20]
        rows = [f"{t},{x},0,{m},0,200,0" for t,x,m in
                [(1,0,0),(1.06,12,12),(1.08,28,19),(1.09,30,21),(1.19,50,41)]]
        gap_motion(ticks,rows,bins)
        report = gap_summary(bins)
        self.assertEqual({key:r["frames"] for key,r in report.items()},
                         dict(other=1,late=1,arrival=1,recovery=1))
        self.assertAlmostEqual(report["arrival"]["capsule"]["p99Cm"],12)
        self.assertAlmostEqual(report["arrival"]["mesh"]["p99Cm"],3)
        for invalid in ([],[2,1],[4,5],[1,float("nan")]):
            with self.assertRaises(ValueError):
                gap_motion(invalid,rows,defaultdict(list))

    def test_sweep_response(self):
        first = "Sweep response prep_ms 6.1 observed_ms 95.0 confirmed 1 glove 1\n"
        late = "Sweep response prep_ms -1.000 observed_ms 301.0 confirmed 0 glove 1\n"
        stats = sweep_response(first+late)
        self.assertEqual((stats["presses"],stats["windups"],stats["confirmed"]),(2,1,1))
        self.assertEqual((stats["medianPrepMs"],stats["medianObservedMs"]),(6.1,95))
        tail = sweep_response(first.replace("95.0","255.0")+first*19+late)
        self.assertEqual((tail["p95ObservedMs"],tail["maxObservedMs"]),(95,255))
        self.assertEqual((tail["observedOver200Ms"],tail["unconfirmed"]),(1,1))
        self.assertIsNone(sweep_response(late)["p95ObservedMs"])
        for bad in ("",first+"Sweep response ?",first.replace("6.1","96.1"),first.replace("glove 1","glove 0")):
            with self.assertRaises(ValueError):
                sweep_response(bad)

    def test_frame_delivery(self):
        frames = [1,1.01,1.02,1.03,1.04,1.05,1.06]
        stats = frame_delivery([.99,1.001,1.002,1.02,-1.025,1.031,1.059,1.07],frames)
        self.assertEqual((stats["intervals"],stats["batched"]),(2,1))
        self.assertAlmostEqual(stats["meanHz"],2/.03)
        self.assertAlmostEqual(stats["p99Ms"],20)
        with self.assertRaises(ValueError):
            frame_delivery([1.001,1.002],frames)

    def test_time_waiting_for_fresh_movement(self):
        frames = [1,1.01,1.07,1.2,1.22,1.23,1.25]
        slow = frame_delivery([1.005,1.006,1.06,-1.19,1.21,1.225],frames)
        self.assertAlmostEqual(slow["spanMs"],70)
        self.assertAlmostEqual(slow["excess35Ms"],25)
        fast = frame_delivery([1.21,1.225,1.24],frames)
        def seat(own,other,sample):
            stream = dict(meanHz=50,p99Ms=60,maxMs=60,above50Ms=1,movingSeconds=5,frameDelivery=sample)
            return dict(id=own,streams={other:stream})
        views = delivery_by_origin(dict(a=seat(1,2,slow),b=seat(2,1,fast)))
        self.assertAlmostEqual(views["remote"]["freshExcess35Pct"],25)

    def test_mixed_frame_caps(self):
        court = Court.__new__(Court)
        court.client_fps = 120
        court.last_seat = "seat9"
        self.assertEqual(court.fps_for("seat1"),120)
        court.mixed_fps = True
        self.assertEqual(court.fps_for('seat0'),120)
        self.assertEqual([court.fps_for(f"seat{i}") for i in range(1,10)],
                         [60,60,120,120,144,144,240,240,120])

    def test_delivery_by_fps(self):
        stream = dict(meanHz=60,p99Ms=33,movingSeconds=10,maxMs=34,above50Ms=0,
                      frameDelivery=dict(meanHz=50,p99Ms=40,batched=2,spanMs=5000,excess35Ms=5))
        groups = delivery_by_fps({
            "a":dict(id=11,fpsCap=60,streams={10:stream,12:stream}),
            "b":dict(id=12,fpsCap=144,streams={"10":stream,"11":dict(stream,meanHz=51)})})
        self.assertEqual(set(groups),{"host->60","host->144","144->60","60->144"})
        self.assertEqual(groups["60->144"]["passed"],0)
        self.assertEqual(groups["144->60"]["passed"],1)
        self.assertEqual(groups["144->60"]["medianFreshHz"],50)
        self.assertEqual(groups["144->60"]["worstFreshP99Ms"],40)
        self.assertEqual(groups["144->60"]["batched"],2)

    def test_network_round(self):
        sun = "Court final 7 0 1 1 0 0 0 0\n"
        moon = "Court final 8 1 1 0 8.5 390 1 2\n"
        own = "Court final 8 1 1 1 8.5 390 1 2\n"
        server = (sun+moon)*38
        self.assertEqual(check_results(server,own*38,1)["damage"],390)
        for peer in [own*29,own*38+sun,own*38+own.replace("390","380"),
                     own.replace("390","3900")*38,moon*38,own.replace("8.5","nan")*38]:
            with self.assertRaises(ValueError):
                check_results(server,peer,1)

    @patch("capture.subprocess.check_output")
    def test_arrow_tilt(self, read):
        for slope in (0,.75,-.75):
            read.return_value = b"".join(bytes((65,215,247) if abs(x-14+(y-14)*slope)<2 else (5,10,20))
                                         for y in range(28) for x in range(28))
            self.assertAlmostEqual(arrow_tilt(Path("probe"),720),slope,delta=.02)
        read.return_value = bytes(28*28*3)
        with self.assertRaises(ValueError):
            arrow_tilt(Path("probe"),720)

    def test_owner_contact(self):
        front = "Court outcome 5 2.5 1 2\n"
        mixed = "Court outcome 6 2.5 2 9\n"
        server = front+mixed
        result = contact_outcomes(server,{5:front,6:mixed})
        self.assertEqual(result["kinds"]["mixed"],1)
        self.assertEqual(result["kinds"]["veil"],1)
        self.assertEqual(contact_outcomes(server,{5:"",6:mixed})["missing"],1)
        for row in (mixed,front*2,front.replace("1 2","1 8"),front.replace("1 2","1 9")):
            with self.assertRaises(ValueError):
                contact_outcomes(server,{5:row,6:mixed})

    def test_incoming_states(self):
        first = "Court incoming 7 1 6 8 -10 0\n"
        second = "Court incoming 7 1 11 2 1 134\n"
        server = first+second
        self.assertEqual(incoming_outcomes(server,{7:second}),
                         dict(sent=2,distinct=2,primary=1,retained=1,recovered=1,missing=0,missingAdjacentSameTick=0,retainedFlanks=1))
        near = "Court incoming 7 1 0 1 -10 0\n"
        # Build 154 received a current timestamp paired with a cleared outcome.
        with self.assertRaisesRegex(ValueError,"Invalid incoming impact"):
            incoming_outcomes(near,{7:near.replace(" 0 1 "," 0 0 ")})
        merged = near.replace(" 0 1 "," 15 1 ")
        bypass = near.replace(" 0 1 "," 1 8 ")
        combined = incoming_outcomes(merged+bypass+near,{7:near})
        self.assertEqual((combined["missing"],combined["missingAdjacentSameTick"]),(2,1))
        self.assertEqual(incoming_outcomes(server,{7:server})["recovered"],0)
        for bad in ("",second.replace("134","130"),second.replace("7 ","8 ")):
            with self.assertRaises(ValueError):
                incoming_outcomes(server,{7:bad})
        with self.assertRaises(ValueError):
            incoming_outcomes(second,{7:second})

    def test_defense(self):
        trace = "".join(f"Defense contact {frame} {int(frame!=35)} {int(frame!=85)} 316 302 {kind} {kind} {loss} 1\n"
                        for frame,kind,loss in zip(range(35,320,50),(0,0,2,8,4,1),(0,0,9.75,39,21.45,39)))
        self.assertEqual(defense_results(trace),[0,0,9.75,39,21.45,39])
        more = "Defense followup 6 8 11 2 9.75 0.100 1\n"
        self.assertEqual(crossfire_results(trace+more),defense_results(trace))
        for bad in ("",more*2,more.replace("6 8","6 2"),more.replace("100 1","100 0")):
            with self.assertRaises(ValueError):
                crossfire_results(trace+bad)
        for bad in (trace*2,trace.replace("35 0 1","35 1 1"),trace.replace("85 1 0","85 1 1"),
                    trace.replace("316","309"),trace.replace("302","312"),trace.replace("2 2 9.75","8 2 9.75"),
                    trace.replace("0 0 0 1","0 0 0 0"),trace.replace("21.45","39")):
            with self.assertRaises(ValueError):
                defense_results(bad)

    def test_guard_contests(self):
        log = ("Guard step 2.0 1 3 2 260 1\nGuard contest 2.3 1 3 2 2 9.75\n"
               "Guard contest 3.1 1 3 2 8 39\nGuard contest 3.1 1 4 2 8 39\n"
               "Guard contest 4.1 1 3 2 8 10\nGuard contest 4.5 0 1 4 4 21.45\n")
        self.assertEqual(guard_contests(log),dict(opportunities=1,front=1,dawn=1,flank=3,flankAfterOpportunity=1))
        with self.assertRaises(ValueError):
            guard_contests(log,True)
        for bad in (log.replace("260","335"),log.replace("9.75","39"),log.replace("1 3","1 2")):
            with self.assertRaises(ValueError):
                guard_contests(bad)

    def test_veil_boundary(self):
        trace = "".join(f"Veil boundary {n} {int(20<=n<160)} {int(n<=111)} {int(64<=n<260)} {int(64<=n<=111)}\n"
                        for n in range(10,321))
        self.assertEqual(veil_boundary(trace),(64,111))
        for bad in ("",trace*2,trace.replace("35 1 1 0 0","35 1 1 0 1"),
                    trace.replace("85 1 1 1 1","85 1 1 1 0"),trace.replace("135 1 0 1 0","135 1 0 1 1")):
            with self.assertRaises(ValueError):
                veil_boundary(bad)

    def test_corner(self):
        text = "".join(f"Corner focus {int(65<=i<258)}\n" for i in range(320))
        for frame,kind,loss in zip(range(35,320,50),(0,2,8,4,1,0),(0,9.75,39,21.45,39,0)):
            text += f"Corner contact {frame} {int(loss>0)} {kind} {loss} 300 1 320\n"
        self.assertEqual(corner_results(text),[0,9.75,39,21.45,39,0])
        for bad in (text.replace("9.75","39"),text.replace("285 0","285 1"),
                    text.replace("300 1","311 1"),text.replace("focus 0","focus 1"),
                    text.replace("320","281"),text.replace("300 1","300 0"),text.replace("135 1 8","135 1 2")):
            with self.assertRaises(ValueError):
                corner_results(bad)

    def test_returning_camera(self):
        samples = [f"Court approach {i} 0 " + ("-22 0 0" if i<270 else "-1580 385 320")
                   for i in range(1,321)]
        regions = sun_floor_regions("\n".join(samples),221)
        self.assertEqual([s[1:] for s in regions],[[221,48],[269,51]])
        self.assertNotEqual(regions[0][0],regions[1][0])
        with self.assertRaises(ValueError):
            sun_floor_regions("\n".join(samples[1:]),221)

    def test_score_trace(self):
        text = "".join(f"Court capture status {i} {int(i>100)*4} 1 0\n" for i in range(1,321))
        self.assertEqual(capture_status(text)[100],(101,4,1,0))
        for bad in [text[:-10],text.replace("101 4","100 4"),text.replace("101 4","101 6"),
                    text.replace("1 0\n","2 0\n")]:
            with self.assertRaises(ValueError):
                capture_status(bad)

    def test_interrupted_miss(self):
        rows=["Court owner swing 0","Court cue 2 local 1","Court approach 287 1 29.97 0 38.10",
              "Court cue 8 local 1","Court approach 288 1 29.97 0 0"]
        text="\n".join(f"[{285+int(i>2)}]LogTemp: Display: {line}" for i,line in enumerate(rows))
        self.assertEqual(interrupted_miss(text),1)
        for bad in [text.replace("swing 0","swing 1"),text.replace("[286]","[287]"),
                    text.replace("38.10","0"),text+"1",text.replace("cue 2","cue 6"),text+"Sweep arc "]:
            self.assertFalse(interrupted_miss(bad))

    def test_interrupted_contact(self):
        rows = ["Court cue 2 local 1","Court cue 6 local 1","Court approach 221 0 1 2 27.5",
                "Court cue 8 local 1","Court approach 222 0 1 2 0"]
        text = "\n".join(f"[{219+int(i>2)}]LogTemp: Display: {line}" for i,line in enumerate(rows))
        self.assertEqual(interrupted_contact(text),1)
        second=("LogInit: Command Line: -BENCHMARK -FPS=30\n[219]LogTemp: Display: Court owner swing 1\n"
                +text.replace("[220]","[221]").replace("[221]LogTemp: Display: Court cue",
                "[220]LogTemp: Display: Court approach 222 0 1 2 27.5\n[221]LogTemp: Display: Court cue"))
        self.assertEqual(interrupted_contact(second),1)
        for bad in (second.replace("FPS=30","FPS=20"),second.replace("swing 1","swing 0"),
                    second.replace("[220]","[222]")):
            self.assertFalse(interrupted_contact(bad))
        for bad in [text.replace("[220]","[221]"),text.replace("27.5","0"),
                    text+"1",text.replace("cue 6","cue 5"),text+"Sweep arc "]:
            self.assertFalse(interrupted_contact(bad))

    def test_wave_entries(self):
        rows = [(0,320),(0,0),(-1500,320),(-630,290),(0,0),(-1400,320),(-624,310)]
        text = "\n".join(f"Court approach {i} 0 {x} 0 {hp}" for i,(x,hp) in enumerate(rows,1))
        self.assertEqual(wave_entries(text,False),dict(respawns=2,pointEntryFrames=[1]))
        with self.assertRaises(ValueError):
            wave_entries(text.replace("-624","-625"),False)
        with self.assertRaises(ValueError):
            wave_entries(text.replace("approach 4","approach 8"),False)

    def test_straight_return(self):
        probe = "Court return 0 -1440 320 0\nCourt return 38 -900 320 0"
        self.assertEqual(check_return(probe,False)["forwardCm"],540)
        for bad in (probe.replace("-900","-1350"),probe.replace("-900 320","-900 390"),
                    probe.replace("38","39"),probe.replace("320","nan")):
            with self.assertRaises(ValueError):
                check_return(bad,False)

    def test_offline_replay(self):
        result = "0 1 72 100 1 1 1 5 324 1 2 0 1 1 90"
        ready = "0 -1 0 0 0 0 0 0 0 0 0 10 1 1 0"
        live = "0 -1 0 0 0 0 0 0 0 0 0 0 1 1 3"
        text = "\n".join(f"Court result {age} {row}" for age,row in
                         [(1,result),(360,result),(365,ready),(395,live)])
        self.assertEqual(check_round(text,False)["damage"],324)
        for bad in [text.replace("100","99"),text.replace("324","300",1),
                    text.replace("10 1 1","9 1 1"),text.replace("365 ",""),
                    text.replace("1 1 3","0 1 3"),text[:-1]+"0"]:
            with self.assertRaises(ValueError):
                check_round(bad,False)
        with self.assertRaises(ValueError):
            check_round(text,True)

    @patch("capture.subprocess.check_output")
    def test_sun_seal_transition(self, read):
        def cyan(area,count,at):
            return b"".join((bytes((55,200,255)) if i>=at else bytes((245,245,240)))*area
                            for i in range(count))
        title = cyan(120*18,60,6)
        floor = cyan(48*32,13,6)
        tail = cyan(48*32,10,0)
        read.side_effect = [title,floor,tail]
        check_seal(Path("test"),True,True)
        for bad in ([title,cyan(48*32,13,7),tail],[title,floor,cyan(48*32,10,2)],
                    [cyan(120*18,60,5),floor,tail]):
            read.side_effect=bad
            with self.assertRaises(ValueError):
                check_seal(Path("test"),True,True)

    @patch("capture.subprocess.check_output")
    def test_seal_transition(self, read):
        def pixels(area, count, active):
            return b"".join((bytes((255,64,0)) if i in active else bytes((255,250,240)))*area
                            for i in range(count))
        for pair,n in ((False,25),(True,46)):
            title = pixels(120*18,n,range(2,n-2))
            rise = pixels(48*32,11,range(2,11))
            fall = pixels(48*32,11,range(9))
            read.side_effect = [title,rise,fall]
            check_seal(Path("test"),pair)
            for bad in ([title,fall,rise],[title,rise,b""],[title,rise,rise],
                        [pixels(120*18,n,range(3,n-2)),rise,fall]):
                read.side_effect = bad
                with self.assertRaises(ValueError):
                    check_seal(Path("test"),pair)

    def test_cass(self):
        log="\n".join(["Court Cass seat 0 3","Court Cass seat 1 3",
             "Court fan 0 3 4 0 0 35 10.5 316 4.25","Court fan 0 3 2 1 0 17.5 0 400 4.25",
             "Court fan 1 3 0 0 0 35 0 300 4.25"])
        self.assertEqual(check_cass(log)["secondary"],1)
        reduced=log+"\nCourt reduced mend 0 0 3.2 200 222.4 320"
        self.assertEqual(check_cass(reduced)["uncappedReducedHeals"],1)
        for bad in (reduced.replace("3.2 ","4.3 "),reduced.replace("222.4","232")):
            with self.assertRaises(ValueError):
                check_cass(bad)
        for old,new in [("17.5","35"),(" 400 "," 200 "),("4.25","4.1"),("10.5","15"),
                        ("2 1 0","4 1 0"),("316","480"),("seat 1","seat 0")]:
            with self.assertRaises(ValueError):
                check_cass(log.replace(old,new))

    def test_support_kit(self):
        rows=["Court support cast 0 1 4 12","Court support cast 0 2 4.6 14","Court support cast 0 3 5.9 0",
              "Court cue 17 local 1","Court cue 18 local 1","Court grace 0 1 38 400",
              "Court cleanse 0 4 6.43 0","Court daybreak 0 1 6.45 1 600 .03333"]
        rows.extend(f"Court daybreak 0 4 {6.4+i/30} 0 0 .03333" for i in range(1,91))
        log="\n".join(rows)
        self.assertEqual(check_support_kit(log,0)["graceAllies"],38)
        for old,new in [("38 400","38 401"),("6.45","6.2"),("6.43","6.5"),("600","601"),("5.9 0","5.9 100"),
                        ("cue 17","cue 18"),("38 400","39 400"),("1 600","2 600")]:
            with self.assertRaises(ValueError):
                check_support_kit(log.replace(old,new),0)

    def test_lineup(self):
        log = "\n".join(f"Court lineup {frame} {side} {170-10*side} 92 10 11 48 49"
                        for frame in (75,150,290) for side in (1,0))
        self.assertEqual(check_lineup(log)["headJointGapCm"],[10,10,10])
        for old,new in [("170","163"),("92","0"),("290","150"),("11","40"),("48","100"),("49","-80")]:
            with self.assertRaises(ValueError):
                check_lineup(log.replace(old,new))

    def test_fan_compare(self):
        run="Court fan owner 0\nCourt approach 0\n"*320
        run+="Court fan 0 hit\nCourt fan 1 hit\nCourt Cass cast 0\nCourt pulse 0\nCourt sanctuary 0\n"
        self.assertEqual(matching_events(run,"other\n"+run)["fan [01]"],2)
        for changed in (run.replace("hit","miss"),run[:-8],run.replace("owner","pose")):
            with self.assertRaises(ValueError):
                matching_events(run,changed)
        with self.assertRaises(ValueError):
            matching_events("","")

    def test_fan_arm(self):
        log="Court fan arm 0.3 0.96\nCourt fan arm 1 0.98\nCourt fan arm 0.13 0.02\n"*4
        self.assertEqual(check_fan_arm(log),12)
        for broken in ("",log.replace("1 0.98","0.5 0.98"),log.replace("0.13","0"),log.replace("0.96","nan")):
            with self.assertRaises(ValueError):
                check_fan_arm(broken)

    def test_player_cass(self):
        rows=["Cass carried fan 5","Cass carried fan 5","Cass first person fan 5","Court fan pose 0 13 0","Court fan pose 5 28 1",
              "Court fan 0 5 3 0 1 35 0 365 6.25"]
        rows.extend(f"Court fan owner {frame} 0 -10 215 -10 -10 -10" for frame in range(1,321))
        rows.extend(f"Court Cass cast 0 {slot} {frame/30}" for slot,frame in enumerate((65,109,128),1))
        rows.extend(f"Court cue {cue} local 1" for cue in range(19,23))
        log="\n".join(rows)
        self.assertEqual(check_play_cass(log,0)["full"],1)
        for old,new in [("fan 5","fan 4"),("owner 320","owner 310"),("215","320"),("cue 21","cue 20"),
                        ("cast 0 1","cast 1 1"),("0 5 3","0 4.5 3"),("28 1","13 0")]:
            with self.assertRaises(ValueError):
                check_play_cass(log.replace(old,new),0)

    def test_hero_menu(self):
        rows = ["45 1 0 0 0 320 1 0 1 1","75 1 1 0 0 320 1 0 1 1",
                "150 1 1 1 4 180 10 2 1 0","240 1 0 1 4 180 10 2 1 1",
                "285 1 0 0 0 320 10 2 1 0","300 1 0 0 0 320 10 2 1 1"]
        log = "\n".join("Court pick "+r for r in rows)+"\nSera first person prism ready\nVael first person equipment ready"
        for frame in (150,285):
            log = log.replace(f"Court pick {frame}",f"Court Sera seat 0 4\nCourt Sera seat 1 4\nCourt pick {frame}")
        self.assertEqual(check_hero_menu(log),6)
        seats="Court Sera seat 0 4\nCourt Sera seat 1 4\nCourt Cass seat 0 3\nCourt Cass seat 1 3\n"
        mixed=log.replace("Court Sera seat 0 4\nCourt Sera seat 1 4\n",seats)
        mixed=mixed.replace("Court pick 240 1 0 1 4 180",
            "Court fan pick 170 3 4 0 180 1\n"+seats+"Cass first person fan 5\nCourt fan pick 200 3 3 1 215 0\nCourt pick 240 1 0 0 3 215")
        self.assertEqual(check_hero_menu(mixed),6)
        for bad in ("200 3 3","fan 5","Cass seat 1 3","170 3 4"):
            with self.assertRaises(ValueError):
                check_hero_menu(mixed.replace(bad,"0"))
        for old,new in [("seat 1","seat 0"),("10 2","11 2"),("75 1 1","75 1 0"),("180","320"),("prism","missing"),("285","286")]:
            with self.assertRaises(ValueError):
                check_hero_menu(log.replace(old,new))

    def test_controls(self):
        rows = ["45 1 1 0 12 96 0 1 1","75 1 1 2 13 98 1 1 1","150 0 0 2 13 98 1 1 1",
                "225 1 1 2 13 98 1 1 1","300 1 1 2 12 96 0 1 1"]
        log = "\n".join("Court controls "+r for r in rows)
        self.assertEqual(check_controls(log),5)
        for old,new in (("150 0 0","150 0 1"),("225 1","225 0"),("98 1 1 1","98 1 0 1"),
                        ("96 0 1 1","96 0 1 0"),("Court controls 75","Lost 75")):
            with self.assertRaises(ValueError):
                check_controls(log.replace(old,new))

    def test_face_trace(self):
        rows = ["Court face 0 0 1 1 1"]*320
        rows += ["Court face 1 0 1 .09 1","Court face 0 1 1 .43 .2"]
        self.assertEqual(check_face("\n".join(rows))["impact"],1)
        for bad in (rows[:-1],rows[:320],rows+["Court face 0 1 0 0 1"],
                    [rows[-1]]+rows[:-1],
                    rows+["Court face 1 0 1 1 1"],
                    rows+["Court face 0 0 1 nan 1"],[]):
            with self.assertRaises(ValueError):
                check_face("\n".join(bad))

    def test_dawn_window(self):
        frames = []
        for i in range(1,321):
            left = (213-i)/30 if i>=78 else -1
            guard = left if 0<left<=4 else -1
            frames.append(f"Dawn frame {i} {left:.5f} {guard:.5f} {int(left>0)} 320")
        log = "\n".join(frames)+"\nDawn damage 3.2000 1 0 21.45\n"
        self.assertEqual(check_dawn(log),dict(warningFrames=15,activeFrames=120,guardedHits=1))
        for old,new in [("21.45","39"),("3.2000 1 0","4.2000 1 0"),("Dawn frame 80 ","Lost 80 "),
                        (frames[77],"Dawn frame 78 4.5 4.5 1 320"),
                        (frames[120],"Dawn frame 121 3.06667 3.06667 0 320")]:
            with self.assertRaises(ValueError):
                check_dawn(log.replace(old,new))

    def test_network_dawn(self):
        rows = []
        for i in range(192):
            t = i*.25
            left = 38.5-t if t>=34 else -1
            guard = left if 0<left<=4 else -1
            charge = min(3*t,100) if t<34 else 3*(t-34)
            rows.append(f"Court dawn {t} {charge} {left} {guard} {int(left>0)} 320")
            rows.append(f"Court fields {int(left>0)} {int(left>0)}")
        log = "\n".join(rows)
        report = dawn_reports(log,192)
        self.assertEqual((report["firstCast"],report["warning"],report["active"]),(34.,2,16))
        for bad in [log.replace("Court fields 1","Court fields 11"),
                    log.replace("Court dawn 34.0 ","Court dawn 32.0 "),
                    log.replace("3.5 3.5 1 320","3.5 -1 1 320"),log[:-3]]:
            with self.assertRaises(ValueError):
                dawn_reports(bad,192)

    def test_status_reports(self):
        log = "Court status 0 0 -10 320\nCourt status 4 15 12.5 281\nCourt status 1 0 13.5 0\n"
        self.assertEqual(status_reports(log,3),dict(states=[0,1,4],directions=[0,15],hitsObserved=2))
        for row in ("6 0 13.5 0","1 16 13.5 0","0 0 13.5 320","2 0 -10 0","2 0 12 0","1 0 nan 0"):
            with self.assertRaises(ValueError):
                status_reports(log+"Court status "+row,4)
        with self.assertRaises(ValueError):
            status_reports(log,4)

    def test_previous_spacing(self):
        trace = ["0,100,0,0,0,0,0","1,120,0,0,0,0,0","2,105,0,0,0,0,0",
                 "3,100,0,0,0,0,0","4,120,0,0,0,0,0"]
        views = dict.fromkeys(range(9),trace)
        eyes = [f"{index},0,0,0,0,0,46,{size},0,0" for index,size in
                [(55,0),(56,12),(57,8),(59,20)]]
        self.assertEqual(proximity(eyes,views,5),{
            "near":{"intervals":1,"above10Cm":1},"far":{"intervals":1,"above10Cm":0}})
        eyes[1] = "56,0,0,0,-5,0,46,12,0,0"
        self.assertEqual(proximity(eyes,views,5,camera=True),{
            "near":{"intervals":2,"above10Cm":1},"far":{"intervals":0,"above10Cm":0}})
        sides=set(range(4))
        own=["0,134,0,0,0,0,0","1,135,0,0,0,0,0",*trace[2:]]
        other=["0,135,0,0,0,0,0","1,134,0,0,0,0,0",*trace[2:]]
        grouped={p:own if p in sides else other for p in views}
        counts=proximity(eyes,grouped,5,camera=True,allies=sides)
        self.assertEqual(counts["ally"],dict(intervals=1,above10Cm=0))
        self.assertEqual(counts["rival"],dict(intervals=1,above10Cm=1))
        self.assertEqual(proximity(eyes,views,5,camera=True,allies=sides)["both"]["intervals"],2)
        with self.assertRaises(ValueError):
            proximity(eyes,views,5,camera=True,allies={0,1,2,10})
        self.assertIsNone(proximity(eyes[1:],views,5))
        late=proximity(eyes[1:],grouped,5,camera=True,allies=sides,frame_ids=list(range(55,60)))
        self.assertEqual(late["rival"],dict(intervals=1,above10Cm=1))
        self.assertEqual(late["ally"]["intervals"],0)
        far={p:["0,135,0,0,0,0,0"]*5 for p in views}
        self.assertEqual(proximity(eyes,far,5,camera=True,allies=sides)["clear"]["intervals"],2)
        with self.assertRaises(ValueError):
            proximity(eyes,{**far,0:["0,nan,0,0,0,0,0"]*5},5,camera=True,allies=sides)
        for invalid in ([55,56,56,58,59],[55,57,56,58,59],[55,56,58,59,60],[55,56,57,58],[56,57,58,59,60],[54,55,56,57,58]):
            with self.assertRaises(ValueError):
                proximity(eyes,views,5,frame_ids=invalid)
        self.assertIsNone(proximity(eyes,{**views,0:trace[:-1]},5))

    def test_follow_clocks(self):
        with tempfile.TemporaryDirectory() as folder:
            server=Path(folder)/"authority"/"match"
            client=Path(folder)/"client"/"match"
            server.mkdir(parents=True)
            client.mkdir(parents=True)
            (client/"court.json").write_text(
                '{"listen":false,"server":10,"a":11,"clients":{"a":{"id":0,"medianPingMs":100}}}')
            (server/"10.ticks").write_text("1.030\n1.040\n1.050\n")
            (server/"10.moves").write_text("0,1,0,0,0,0,0\n1,1,0,0,126,0,340\n")
            (server/"10.motion").write_text("0,0,1\n1,0,1\n")
            (client/"11.frames").write_text("1.0\n")
            (client/"11.frameids").write_text("55\n")
            (client/"11.eye").write_text("55,0,0,0\n")
            (client/"11.visual").write_text("1,1,100,0,100,0,340,0\n")
            result=follow_measure(client,server,40)["opening"]
            self.assertEqual((result["samples"],result["leadMedian"],result["rawMedian"]),(1,8,26))
            with self.assertRaises(ValueError):
                follow_measure(client,server,90)
            (client/"11.frameids").write_text("56\n")
            with self.assertRaises(ValueError):
                follow_measure(client,server,40)

    def test_follow_rates(self):
        groups={k:dict(intervals=n,above10Cm=j) for k,n,j in
                [("ally",80,1),("both",20,1),("clear",100,1),("unknown",0,0)]}
        report=dict(cameraSpacing=dict(explicit=1,groups=groups),
                    clients=dict(a=dict(view=dict(intervals=200,eye=dict(above5Cm=4,above10Cm=3)))))
        stats=camera_rates(report)
        self.assertEqual(stats["above10Per10k"],150)
        self.assertEqual(stats["nearAbove10Per10k"],200)
        groups["unknown"]["intervals"]=1
        with self.assertRaises(ValueError):
            camera_rates(report)

    def test_follow_errors(self):
        self.assertEqual(follow_errors((100,0),(340,0),(26,0),.065),("opening",26.,8.))
        self.assertEqual(follow_errors((100,0),(-340,0),(-9,0),.065),("closing",9.,9.))
        self.assertEqual(follow_errors((100,0),(0,300),(0,-3),.04),("crossing",3.,15.))
        self.assertIsNone(follow_errors((100,0),(99,0),(1,0),.04))
        self.assertIsNone(follow_errors((135,0),(300,0),(1,0),.04))

    def test_follow_changes(self):
        row="Court follow 121 18\n"
        self.assertEqual(follow_changes(row),dict(live=121,replay=18))
        for bad in ("",row*2,"Court follow 0 -1","Court follow 9 nan"):
            with self.assertRaises(ValueError):
                follow_changes(bad)

    def test_camera_groups(self):
        sample=dict(intervals=10,eye=dict(above10Cm=1))
        rows={k:dict(intervals=0,above10Cm=0) for k in ("clear","ally","rival","both")}
        rows["ally"]=dict(intervals=10,above10Cm=1)
        clients={"a":dict(eyeGroups135=rows,view=sample,explicitFrameIds=True),
                 "b":dict(eyeGroups135=None,view=sample,explicitFrameIds=False)}
        stats=camera_groups(clients)
        self.assertEqual((stats["aligned"],stats["explicit"],stats["clients"]),(1,1,2))
        self.assertEqual(stats["groups"]["unknown"],rows["ally"])
        self.assertEqual(stats["groups"]["clear"]["intervals"],0)
        rows["ally"]["intervals"]=9
        with self.assertRaises(ValueError):
            camera_groups(clients)

    def test_eye_motion(self):
        base = [f"{i},0,0,100,0,0,146,0,0,0" for i in range(101)]
        samples = base + ["101,13,0,100,6,0,146,10,0,0",
                          "102,16,0,100,12,0,146,0,0,0",
                          "103,19,0,100,19,0,146,0,0,0",
                          "104,1019,0,100,1019,0,146,1000,0,0"]
        result = eye_motion(samples)
        self.assertEqual(result["largeDiscontinuities"],1)
        self.assertEqual(result["capsule"]["maxCm"],10)
        self.assertEqual(result["eye"]["maxCm"],4)
        self.assertEqual(result["eye"]["squaredCm"],34)
        self.assertEqual(result["minimumGivenPrevious"]["maxCm"],0)
        # Residual -7 cm plus a 20 cm correction needs 27 cm of compensation.
        capped = eye_motion(samples[:102]+["102,33,0,100,21,0,146,20,0,0"])
        self.assertEqual(capped["minimumGivenPrevious"]["maxCm"],15)
        self.assertEqual(capped["eye"]["above10Cm"],1)
        opposite = eye_motion(samples[:102]+["102,-7,0,100,5,0,146,-20,0,0"])
        self.assertEqual(opposite["minimumGivenPrevious"]["maxCm"],1)
        prior = [f"{i},0,0,0" for i in range(len(samples))]
        self.assertEqual(eye_motion(samples,prior)["eye"]["squaredCm"],100)
        for bad in (prior[1:],prior[::-1],prior[:-1]+["104,nan,0,0"],prior[:-1]+["104,1,0,0"]):
            with self.assertRaises(ValueError):
                eye_motion(samples,bad)
        for bad in ["101,0,0,100,13,0,146,0,0,0","101,0,0,100,1,0,146,1000,0,0",
                    "100,0,0,100,0,0,146,0,0,0","101,nan,0,100,0,0,146,0,0,0"]:
            with self.assertRaises(ValueError):
                eye_motion(base+[bad])

    def test_rendered_court(self):
        log = ('systemresolution.resx="1280" systemresolution.resx="1920" systemresolution.resy="1080" '
               'LogRHI: Using Forced RHI: D3D11 Basalt court visuals loaded '
               'Vael articulated hand ready. Bones 16 ' + 'Vael review mesh and six clips loaded. '*10)
        frames = [str(i/144) for i in range(4321)]
        traces = dict.fromkeys(range(9),frames)
        self.assertAlmostEqual(rendered_timing(log,frames,traces)["hz"],144)
        full = dict.fromkeys(range(11),frames)
        stress = log+'Vael review mesh and six clips loaded. '*2
        self.assertAlmostEqual(rendered_timing(stress,frames,full,6)["hz"],144)
        for text, streams in ((stress,traces),(log,full)):
            with self.assertRaises(ValueError):
                rendered_timing(text,frames,streams,6)
        for bad in [log.replace("16","1"),log.replace("D3D11","Null"),
                    log+' systemresolution.resy="720"']:
            with self.assertRaises(ValueError):
                rendered_timing(bad,frames,traces)
        with self.assertRaises(ValueError):
            rendered_timing(log,frames[:-1],traces)

    def test_dedicated_project_paths(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            project = root/"editor copy"/"Fracture.uproject"
            game = root/"cooked"/"Binaries"/"Win64"/"Fracture.exe"
            (root/"cooked"/"Content"/"Paks").mkdir(parents=True)
            session = Court(game,Path("editor"),0,144,project)
            session.report["server"] = 7
            self.assertEqual(session.path(Mock(pid=7),"drive"),
                             project.parent/"Saved"/"Smoke"/session.token/"7.drive")
            self.assertEqual(session.path(Mock(pid=8),"drive"),
                             root/"cooked"/"Saved"/"Smoke"/session.token/"8.drive")

    @patch("smoke.subprocess.CREATE_NO_WINDOW", 0x08000000, create=True)
    @patch("smoke.subprocess.Popen")
    def test_no_desktop_windows(self, launch):
        session = Session.__new__(Session)
        session.editor, session.directory = Path("editor"), Path("logs")
        session.packaged = False
        session.token, session.port, session.peers, session.report = "test", 7777, {}, {}
        for name in ("server", "first", "second"):
            session.start(name)
            args = launch.call_args.args[0]
            for flag in ("-RenderOffScreen", "-nullrhi", "-unattended", "-nosplash",
                         "-MULTIHOME=127.0.0.1"):
                self.assertIn(flag, args)
            self.assertEqual(launch.call_args.kwargs["creationflags"], 0x08000000)

        session.rendered_peer = "seat9"
        session.start("seat9")
        args = launch.call_args.args[0]
        self.assertNotIn("-nullrhi",args)
        for flag in ("-RenderOffScreen","-unattended","-nosound","-CourtRenderTest","-ResX=1920","-ResY=1080","-d3d11"):
            self.assertIn(flag,args)
        self.assertFalse(any(arg.startswith("-trace") for arg in args))
        session.insights = True
        for seat in ("server","seat9","seat2"):
            session.start(seat)
            args = launch.call_args.args[0]
            self.assertEqual("-trace=cpu,frame" in args,seat!="seat2")
            self.assertEqual(f"-tracefile={session.directory/(seat+'.utrace')}" in args,seat!="seat2")
        session.insights = False
        session.burst = session.full_court = True
        for session.packaged in (True,False):
            for seat in ("server","seat9"):
                session.start(seat)
                args = launch.call_args.args[0]
                self.assertEqual("-CourtBurst" in args,seat=="server")
                if seat=="server":
                    for flag in ("-RenderOffScreen","-nullrhi","-nosound","-unattended","-FullCourt"):
                        self.assertIn(flag,args)
                self.assertNotIn("-CourtOpenBurst",args)
        session.follow=True
        for seat in ("server","seat0","seat9"):
            session.start(seat)
            self.assertEqual("-CourtFollow" in launch.call_args.args[0],seat!="server")
        session.follow=False
        session.open_burst=True
        for seat in ("server","seat9"):
            session.start(seat)
            args=launch.call_args.args[0]
            for flag in ("-CourtBurst","-CourtOpenBurst"):
                self.assertEqual(flag in args,seat=="server")
        session.open_burst = session.burst = session.packaged = False
        session.motion = session.uncombined = session.full_court = True
        session.lag, session.jitter, session.loss = 40,12,1
        for name in ("server","seat0"):
            session.start(name)
            args = launch.call_args.args[0]
            self.assertIn("-FullCourt",args)
            self.assertEqual("-PktLoss=1" in args, name=="seat0")
            self.assertEqual("p.NetEnableMoveCombining 0" in " ".join(args),name=="seat0")

        session.packaged = True
        session.start("server")
        args = launch.call_args.args[0]
        self.assertIn("-ExecCmds=t.MaxFPS 64",args)
        self.assertFalse(any(a.startswith("-ini:") for a in args))
        self.assertNotIn("-CourtTwelve",args)
        session.team_size = 6
        for name in ("server","seat11"):
            session.start(name)
            self.assertIn("-CourtTwelve",launch.call_args.args[0])
        session.team_size = 5
        session.spring = True
        session.fast_replication = True
        session.host_hz = 96
        session.start("server")
        args = launch.call_args.args[0]
        self.assertNotIn("-CourtSpring",args)
        self.assertIn("-CourtFastReplication",args)
        self.assertIn("-ExecCmds=t.MaxFPS 96",args)
        session.packaged = False
        session.project = Path("separate project/Fracture.uproject")
        session.start("server")
        dedicated = launch.call_args.args[0]
        self.assertEqual(dedicated[1],str(session.project))
        self.assertEqual(launch.call_args.kwargs["cwd"],session.project.parent)
        self.assertIn("-server",dedicated)
        self.assertIn("-MULTIHOME=127.0.0.1",dedicated)
        self.assertIn("-CourtFastReplication",dedicated)
        self.assertIn("-ini:Engine:[/Script/Engine.Engine]:NetClientTicksPerSecond=1152",dedicated)
        self.assertIn("-ini:Engine:[/Script/OnlineSubsystemUtils.IpNetDriver]:NetServerMaxTickRate=96",dedicated)
        self.assertNotIn("-ExecCmds=t.MaxFPS 96",dedicated)
        session.packaged = True
        self.assertIn("-ini:Engine:[/Script/Engine.Engine]:NetClientTicksPerSecond=1152",args)
        self.assertIn("-ini:Engine:[/Script/OnlineSubsystemUtils.IpNetDriver]:NetServerMaxTickRate=96",args)
        session.start("seat9")
        args = launch.call_args.args[0]
        self.assertFalse(any(a.startswith("-ini:") for a in args))
        self.assertIn("-CourtSpring",args)
        self.assertNotIn("-CourtFastReplication",args)
        self.assertNotIn("-CourtCatchup",args)
        session.spring = False
        session.catchup = True
        session.start("server")
        self.assertNotIn("-CourtCatchup",launch.call_args.args[0])
        session.start("seat8")
        self.assertIn("-CourtCatchup",launch.call_args.args[0])
        self.assertNotIn("-CourtSpring",launch.call_args.args[0])

        session.catchup = False
        session.remainder = True
        session.film = True
        session.rendered_peer = "seat8"
        session.start("seat8")
        args = launch.call_args.args[0]
        for flag in ("-CourtFilm","-RenderOffScreen","-unattended","-ResX=1280","-ResY=720"):
            self.assertIn(flag,args)
        self.assertNotIn("-nullrhi",args)
        self.assertFalse(any("p.NetShowCorrections" in flag for flag in args))
        self.assertIn("-CourtRemainder",launch.call_args.args[0])
        self.assertNotIn("-CourtCentered",args)
        session.centered = True
        session.start("seat8")
        self.assertIn("-CourtCentered",launch.call_args.args[0])
        self.assertNotIn("-CourtCatchup",launch.call_args.args[0])
        session.start("server")
        self.assertNotIn("-CourtCentered",launch.call_args.args[0])

    def test_mixed_observers(self):
        session = Court.__new__(Court)
        session.last_seat = "seat9"
        session.mixed_fps = True
        for phase, ids in (("first",[1,4,5,8]),("second",[2,3,6,7])):
            session.split_continuity = phase
            self.assertFalse(session.uses_continuity("server"))
            self.assertEqual([i for i in range(10) if session.uses_continuity(f"seat{i}")],ids+[9])
            session.split_remainder = phase
            self.assertFalse(session.uses_remainder("server"))
            seats = [i for i in range(10) if session.uses_remainder(f"seat{i}")]
            self.assertEqual(seats,ids)
            self.assertEqual(sum(i%2 for i in seats),2)
            self.assertEqual([session.fps_for(f"seat{i}") for i in seats],[60,120,144,240])

    def test_balanced_observers(self):
        session = Session.__new__(Session)
        for phase, ids in (("first",[1,2,5,6]),("second",[3,4,7,8])):
            session.split_catchup = phase
            self.assertFalse(session.uses_catchup("server"))
            self.assertEqual([i for i in range(10) if session.uses_catchup(f"seat{i}")],ids)

    @patch("capture.subprocess.check_output")
    def test_final_video_count(self, probe):
        probe.return_value = "320\n"
        verify_movie("test.mp4",320)
        for output in ("319","321","N/A","decode error\n320"):
            probe.return_value = output
            with self.assertRaises(ValueError):
                verify_movie("test.mp4",320)

    def test_observer_sweeps(self):
        ally = "Observed sweep 0 0.1400 310.00\n"
        rival = "Observed sweep 1 0.0000 150.00\n"
        self.assertEqual(observed_sweeps(ally+rival+rival),[1,2])
        for bad in (ally.replace("310","309"),rival.replace("150","149"),
                    ally.replace("310","1201"),rival.replace("0.0000","0.1410")):
            with self.assertRaises(ValueError):
                observed_sweeps(bad)

    def test_sweep_events(self):
        miss = "Sweep arc 1.05 1 0 0\n"
        hit = "Sweep arc 2.06 2 1 2\n"
        self.assertEqual(sweep_events(miss+hit),[(1,0),(2,1)])
        for data in (hit+hit,hit+miss,hit.replace("2.06","2.3"),hit.replace("1 2","0 2")):
            with self.assertRaises(ValueError):
                sweep_events(data)

    def test_sightline_difference(self):
        self.assertEqual(difference(bytes(6),bytes([24,0,0,0,25,0])),.5)
        self.assertEqual(difference(bytes([255,250,249]),bytes(3)),1)
        for first,second in ((b"",b""),(bytes(4),bytes(4)),(bytes(3),bytes(6))):
            with self.assertRaises(ValueError):
                difference(first,second)

    def test_film_clock(self):
        self.assertEqual(film_counts([1,1.01,1.012,1.049,11]),[1,0,2,597,1])
        self.assertEqual(film_counts([5+i/60 for i in range(601)]),[1]*601)
        # A real gap followed by sub-frame jitter should hold only once.
        times = [i/60+(0 if i<100 else (1.4+.2*(i%2))/60) for i in range(601)]
        self.assertEqual(film_counts(times),[1]*99+[2]+[1]*501)
        self.assertEqual(film_counts([5+i/60+(i%2)*.01 for i in range(601)]),[1]*601)
        with self.assertRaises(ValueError):
            film_counts([1,1,11])
        with self.assertRaises(ValueError):
            film_counts([1,1.02,3])

    def test_shared_movers(self):
        clients = {}
        for i in range(1,10):
            value = dict(p99Cm=1 if i%2 else 2)
            samples = dict(steady=dict(mesh=value,stepChange=value,offset=value))
            clients[f"seat{i}"] = dict(id=i,fpsCap=60,remainder=bool(i%2),
                                      streams={j:samples for j in range(10) if j!=i})
        result = paired_motion(clients)
        self.assertEqual(result["pair1"]["origins"],list(range(3,10)))
        self.assertEqual(result["pair7"]["mesh"]["lower"],7)
        self.assertEqual(result["pair3"]["offset"]["medianChangeCm"],-1)
        for c in clients.values():
            c["continuity"] = not c["remainder"]
        swapped = paired_motion(clients,"continuity")
        self.assertEqual(swapped["pair3"]["offset"]["medianChangeCm"],1)
        self.assertIn("continuityCm",swapped["pair3"]["offset"])
        clients["seat2"]["fpsCap"] = 120
        with self.assertRaises(ValueError):
            paired_motion(clients)

    def test_origin(self):
        good = dict(meanHz=55,p99Ms=35,maxMs=40,above50Ms=0,movingSeconds=5)
        slow = dict(good,meanHz=54,maxMs=70,above50Ms=2)
        a = dict(id=7,streams={"8":slow,"9":good})
        b = dict(id=8,streams={7:good,9:good})
        views = delivery_by_origin(dict(a=a,b=b))
        self.assertEqual(views["host"]["passed"],2)
        self.assertEqual(views["remote"]["passed"],1)
        self.assertEqual(views["remote"]["above50Ms"],2)
        self.assertAlmostEqual(views["remote"]["gapsAbove50PerMovingMinute"],12)
        self.assertEqual(views["remote"]["medianHz"],54.5)
        del a["streams"]["9"], b["streams"][9]
        self.assertNotIn("host",delivery_by_origin(dict(a=a,b=b)))

    def test_turning_drill(self):
        yaw, speed, pitch = 179, 0, 0
        rows = []
        for frame in range(1,321):
            side = (1 if (frame-96)%48<24 else -1) if 108<=frame<252 else 0
            rows.append(f"Court weave {frame} {side} {yaw} {speed} 320 {pitch}")
            yaw = (yaw-2.88*side+180)%360-180
            pitch += .36*side
            speed = 350*side
        trace = chr(10).join(rows)
        self.assertEqual(check_weave(trace)["turnFrames"],144)
        inverted = chr(10).join(r.rsplit(" ",1)[0]+" "+str(-float(r.split()[-1])) for r in rows)
        for broken in (inverted,trace.replace("350","0"),trace.replace(" 179 "," nan "),trace.split(chr(10),1)[1],
                       chr(10).join(" ".join(r.split()[:4]+["0"]+r.split()[5:]) for r in rows)):
            with self.assertRaises(ValueError):
                check_weave(broken)

    def test_close_range_streaks(self):
        rows = [(320,210,400),(320,211,400),(320,212,150),(0,212,400),
                (320,212,400),(320,311,400),(320,212,180)]
        lines = [f"Court approach {i} 0 0 0 {hp} 200 {gap} {front} 0"
                 for i,(hp,gap,front) in enumerate(rows,1)]
        stats = approach_stats(chr(10).join(lines),False,len(lines))
        self.assertEqual(stats["rivalInReachFrames"],5)
        self.assertEqual(stats["emptyFrontWithRivalFrames"],3)
        self.assertEqual(stats["longestStableRivalRangeFrames"],2)

    def test_opening_space(self):
        lines = [f"Court approach {i} 1 900 0 320 105 500 500 0" for i in range(1,321)]
        lines[99] = "Court approach 100 1 430 0 281 120 110 110 2"
        lines[100] = "Court approach 101 1 425 0 0 120 110 110 2"
        stats = approach_stats("\n".join(lines),True)
        self.assertEqual(stats["alive"],319)
        for key in ("pointFrame","reachFrame","damageFrame"):
            self.assertEqual(stats[key],100)
        for key in ("frontUnder120","frontUnder150","groupedFront","rivalUnder150"):
            self.assertEqual(stats[key],1)
        for bad in (lines[:-1],lines[:5]+lines,lines[1:],lines+["Court approach 321 1 0 0 nan 99 100 99 2"]):
            with self.assertRaises(ValueError):
                approach_stats("\n".join(bad),True)
        with self.assertRaises(ValueError):
            approach_stats("\n".join(lines),False)

    def test_decision_timing(self):
        def trace(rate,old=0):
            return "".join(f"Drill decision {i//5} {i%5} {j/rate:.6f} {int(j==0)} {old}\n"
                           for i in range(1,10) for j in range(12))
        self.assertAlmostEqual(decision_timing(trace(10),45)["effectiveHz"],10)
        self.assertAlmostEqual(decision_timing(trace(9,1),45,True)["effectiveHz"],9,places=5)
        self.assertEqual(decision_timing(trace(10)+"Drill decision 1 4 3.5 1 0\n",64)["intervals"],99)
        for bad in ("",trace(9),trace(10,1),trace(10)[30:],trace(10)+trace(10)):
            with self.assertRaises(ValueError):
                decision_timing(bad,45)

    def test_fixed_fight_rate(self):
        for hz in (45,60,64,144):
            count = (hz*320+29)//30
            rows = [f"Court approach {n} 0 -900 0 320 105 500 500 0" for n in range(1,count+1)]
            self.assertEqual(approach_stats("\n".join(rows),False,count)["alive"],count)
            with self.assertRaises(ValueError):
                approach_stats("\n".join(rows[:320]),False,count)

    def test_recorded_audio(self):
        self.assertEqual(audio_stats([.25,-.25]*100, 100), (.25,.25,.5))
        for data in ([0]*200, [.5]*200, [float("nan"),0]*100, [1.,-.5]*100, [.25,-.25]*99):
            with self.assertRaises(ValueError):
                audio_stats(data, 100)

    def test_relative_livery(self):
        for viewer in (0, 1):
            friend = f"Vael livery viewer={viewer} side={viewer} rival=0"
            opponent = f"Vael livery viewer={viewer} side={1-viewer} rival=1"
            valid = (friend + "\n" + opponent + "\n") * 5
            check_livery(valid, viewer)
            for text in (valid + friend, valid.replace(opponent, "", 1),
                         valid.replace("rival=1", "rival=0"), ""):
                with self.assertRaises(ValueError):
                    check_livery(text, viewer)
            with self.assertRaises(ValueError):
                check_livery(valid, 1-viewer)

    def test_extraction_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            exe = folder/"staged.exe"
            target = folder/"build.zip"
            exe.write_bytes(b"current")
            with zipfile.ZipFile(target, "x") as archive:
                archive.write(exe, "Game/Game.exe")
            expected = {"Game/Game.exe": exe}
            verify_extraction(target, folder/"fresh", expected)
            with self.assertRaises(FileExistsError):
                verify_extraction(target, folder/"fresh", expected)
            exe.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                verify_extraction(target, folder/"different", expected)

    def test_listen_host_budget(self):
        engine = ConfigParser()
        engine.read(Path(__file__).resolve().parents[1]/"Config"/"DefaultEngine.ini")
        rate = engine.getint("/Script/OnlineSubsystemUtils.IpNetDriver","NetServerMaxTickRate")
        self.assertGreaterEqual(rate,60)
        budget = engine.getint("/Script/Engine.Engine","NetClientTicksPerSecond")
        self.assertGreaterEqual(budget,11*rate)
        game = ConfigParser()
        game.read(Path(__file__).resolve().parents[1]/"Config"/"DefaultGame.ini")
        settings = game["/Script/Engine.GameNetworkManager"]
        self.assertGreaterEqual(settings.getint("ClientNetSendMoveThrottleOverPlayerCount"),12)
        self.assertLess(settings.getfloat("ClientNetSendMoveDeltaTime"),1/rate)

    def test_network_emulation(self):
        session = Session.__new__(Session)
        self.assertEqual(session.emulation(), {})
        session.lag = 40
        self.assertEqual(session.emulation(), dict(PktLag=40, PktIncomingLagMin=40,
                                                  PktIncomingLagMax=40))
        session.jitter, session.loss = 12, 1
        self.assertEqual(session.emulation(), dict(PktLag=40, PktLagVariance=12,
                         PktIncomingLagMin=28, PktIncomingLagMax=52, PktLoss=1, PktIncomingLoss=1))

        session.variation = "upload"
        self.assertEqual(session.emulation(), dict(PktLag=40, PktLagVariance=12,
                         PktIncomingLagMin=40, PktIncomingLagMax=40, PktLoss=1, PktIncomingLoss=1))
        session.variation = "download"
        self.assertEqual(session.emulation(), dict(PktLag=40,
                         PktIncomingLagMin=28, PktIncomingLagMax=52, PktLoss=1, PktIncomingLoss=1))

    def test_full_court(self):
        sides = {f"seat{i}":i%2 for i in range(10)}
        rows = {name:FIRST._replace(players=10, owned=side, sun_bots=0, moon_bots=0)
                for name, side in sides.items()}
        rows["server"] = HOST._replace(players=10, sun_bots=0, moon_bots=0)
        self.assertTrue(seated(rows,sides,False))
        for bad in (dict(owned=1),dict(sun_bots=1),dict(players=9),dict(sun_score=15)):
            self.assertFalse(seated(dict(rows,seat0=rows["seat0"]._replace(**bad)),sides,False))
        del rows["seat0"], sides["seat0"]
        sides["server"] = 0
        rows["server"] = rows["server"]._replace(owned=0)
        self.assertTrue(seated(rows,sides,True))

    def test_life_times(self):
        def row(t,x,hp):
            return f"{t},0,{x},0,100,0,0,0,{hp},0,0,0,0"
        lines = [row(0,-1400,320),row(1,-625,320),row(2,-500,281),row(3,0,240),
                 row(4,0,0),row(5,0,0),row(8,-1310,320),row(9,-650,281)]
        self.assertEqual(life_times(lines),[
            dict(start=0,point=2,damage=2,defeat=4),
            dict(start=8,point=None,damage=9,defeat=None)])
        for bad in ([],[row(1,0,0)],lines+[row(8,0,200)],lines+[row(10,0,321)]):
            with self.assertRaises(ValueError):
                life_times(bad)

    def test_twelve(self):
        sides = {f"seat{i}":i%2 for i in range(1,12)}
        rows = {name:FIRST._replace(players=12, owned=side, sun=6, moon=6, sun_bots=0, moon_bots=0)
                for name, side in sides.items()}
        sides["server"] = 0
        rows["server"] = HOST._replace(players=12, owned=0, sun=6, moon=6, sun_bots=0, moon_bots=0)
        self.assertTrue(seated(rows,sides,True,6))
        self.assertFalse(seated(rows,sides,True))
        del sides["seat11"], rows["seat11"]
        rows = {k:r._replace(players=11, moon_bots=1) for k,r in rows.items()}
        self.assertTrue(seated(rows,sides,True,6))
        self.assertFalse(seated(dict(rows,server=rows["server"]._replace(moon_bots=0)),sides,True,6))

    def test_recap(self):
        live = "Court recap 281 0 0 0 39\n"
        down = "Court recap 0 11 3 4.75 8\n"
        cases = recap_reports(live+down+down+live+down,5)
        self.assertEqual(len(cases["episodes"]),2)
        self.assertEqual(cases["resets"],1)
        self.assertEqual(cases["episodes"][0]["opponents"],3)
        for bad in ("",down,down+down.replace(" 11 "," 12 "),down+live.replace("281 0","281 11"),
                    live+down.replace(" 11 "," 8 "),live+down.replace(" 3 "," 6 "),
                    live+down.replace("4.75","nan")):
            with self.assertRaises(ValueError):
                recap_reports(bad,2)

    def test_server_timing_display(self):
        rows = [f"Court pacing {i%65536} 64.000 15.625" for i in range(65530,65560)]
        metrics = pacing_reports("\n".join(rows))
        self.assertEqual(metrics["averageHz"],64)
        self.assertEqual(metrics["maximumMs"],15.625)
        for bad in (rows[:5],rows+rows[-1:],rows[:4]+rows[6:],
                    rows+["Court pacing 24 64.000 2.0"],rows+["Court pacing 24 nan 15.625"]):
            with self.assertRaises(ValueError):
                pacing_reports("\n".join(bad))

    def test_server_move_cadence(self):
        times = [i/64 for i in range(641)]
        rows = [f"{i},{i},{i//2},{i//4},0,200" for i in range(641)]
        metrics = move_cadence(rows,times)
        self.assertEqual(metrics["receivedHz"],64)
        self.assertEqual(metrics["processedHz"],32)
        self.assertEqual(metrics["positionHz"],16)
        self.assertEqual(metrics["unchangedTicks"],320)
        self.assertEqual(metrics["longestUnchangedMs"],15.625)
        rows[99] = "99,99,49,24,0,0"
        self.assertEqual(move_cadence(rows,times)["intervals"],638)
        for bad in (rows[:-1],rows[:10]+rows[11:],rows[500:],rows+[rows[-1]],
                    ["0,0,nan,0,0,200"]+rows[1:]):
            with self.assertRaises(ValueError):
                move_cadence(bad,times)

    def test_short_window(self):
        steady = [20+i/64 for i in range(129)]
        self.assertEqual(slowest_window(steady,64)["hz"],64)
        # Eight missed updates across a quarter-second boundary.
        gap = slowest_window(steady[:28]+steady[36:],64)
        self.assertEqual(gap["intervals"],16)
        self.assertEqual(gap["durationMs"],375)
        self.assertEqual(gap["startSec"],12/64)
        self.assertAlmostEqual(gap["hz"],16/.375)
        self.assertEqual(slowest_window([i/144 for i in range(37)],144)["intervals"],36)
        for bad in (steady[:16],steady+[1],steady+[float("nan")]):
            with self.assertRaises(ValueError):
                slowest_window(bad,64)

    def test_frame_overlap(self):
        frames = [1.,1.01,1.08,1.09,1.1,1.12,1.14,1.16]
        stats = frame_overlap([1.005,1.08,1.145,-1.2,1.3],frames)
        self.assertEqual(stats["overlapCount"],1)
        self.assertAlmostEqual(stats["maxOverlapMs"],70)
        self.assertAlmostEqual(stats["maxOtherGapOver50Ms"],65)
        self.assertEqual(frame_overlap([1.07,1.14],frames)["overlapCount"],0)
        for bad in ([],[1,1],[1,float("nan")],[2,1]):
            with self.assertRaises(ValueError):
                frame_overlap([1.,1.1],bad)

    def test_replication_passes(self):
        times = [i/128 for i in range(1281)]
        rows = [f"{i},{i},{i},{i},0,200,{i//2},100" for i in range(1281)]
        stats = move_cadence(rows,times)
        self.assertEqual(stats["scheduledHz"],64)
        self.assertEqual(stats["passesHz"],64)
        self.assertEqual(stats["pawnHz"],100)
        rows = [f"{i},{i},{i},{i},0,200,{i},160" for i in range(1281)]
        self.assertEqual(move_cadence(rows,times)["scheduledHz"],128)
        for suffix in ("",",-1,160",",0,160",",5.1,160",",5,100",",5,nan"):
            bad = rows.copy()
            bad[5] = "5,5,5,5,0,200"+suffix
            with self.assertRaises(ValueError):
                move_cadence(bad,times)
        with self.assertRaises(ValueError):
            move_cadence([f"{i},{i},{i},{i},0,200,0,100" for i in range(1281)],times)

    def test_continuity_reference(self):
        rows = [f"{i/100},{2*i},0,{2*i+1},0,200,0" for i in range(201)]
        shifts = [f"{i/100},1,0" for i in range(201)]
        raw,stats = continuity_reference(rows+["2.01,398,0,398,0,0,0"],shifts+["2.01,0,0"])
        self.assertEqual(raw["offset"]["maxCm"],0)
        entry = dict(steady=raw,reference=raw,continuity=stats)
        clients = dict(a=dict(id=1,fpsCap=60,streams={2:entry,3:{}}),
                       b=dict(id=2,fpsCap=144,streams={"1":entry}))
        result = continuity_by_fps(clients)
        self.assertEqual(result[60]["largerSteps"],1)
        self.assertEqual(result[144]["adjusted"]["streams"],1)
        self.assertEqual(stats,dict(maxShiftCm=1,turns=1,maxAddedStepCm=1,largerSteps=1,
                                    following=0,largerFollowing=0))
        _,later = continuity_reference(rows+["2.01,398,0,399,0,0,0","2.02,397,0,397,0,0,0",
                                            "2.08,396,0,396,0,0,0"],
                                        shifts+["2.01,1,0","2.02,0,0","2.08,0,0"])
        self.assertEqual((later["largerSteps"],later["following"],later["largerFollowing"]),(0,1,1))
        for bad in ([],["0.5,0,0"],["0,1.1,1.1"],["0,nan,0"]):
            with self.assertRaises(ValueError):
                continuity_reference(rows,bad+shifts[1:])
        with self.assertRaises(ValueError):
            continuity_reference(["0,0,0,21,0,200,0"]+rows[1:],shifts)

    def test_proxy_displacement(self):
        rows = [f"{i/100},{2*i+6*(i%2)},0,{2*i},0,200,0" for i in range(201)]
        stats = displacement(rows+["2.01,500,0,500,0,0,0"])
        self.assertEqual(stats["frames"],200)
        self.assertEqual(stats["triples"],199)
        c = dict(a=dict(id=1, streams={2:dict(steady=stats),3:{}}),
                 b=dict(id=2, streams={"1":dict(steady=stats)}))
        self.assertEqual(model_motion(c,["a"])["streams"],1)
        self.assertEqual(model_motion(c,["b"])["frames"],200)
        summary = model_motion(c)
        self.assertEqual(summary["streams"],2)
        self.assertEqual(summary["triples"],398)
        self.assertEqual(summary["frames"],400)
        self.assertAlmostEqual(summary["maxOffsetCm"],6)
        self.assertAlmostEqual(summary["medianP99Cm"]["stepChange"],0)
        with self.assertRaises(ValueError):
            model_motion(dict(a=c["a"]))
        self.assertAlmostEqual(stats["stepChange"]["maxCm"],0)
        skipped = rows.copy()
        skipped[100] = "1,0,0,0,0,0,0"
        split = displacement(skipped)
        self.assertEqual(split["triples"],196)
        self.assertAlmostEqual(split["stepChange"]["maxCm"],0)
        uneven = [f"{i/100},0,0,{2*i},0,200,0" for i in range(201) if i%3]
        self.assertAlmostEqual(displacement(uneven)["stepChange"]["maxCm"],0)
        self.assertEqual(stats["capsule"]["above5Cm"],200)
        self.assertAlmostEqual(stats["mesh"]["maxCm"],0)
        self.assertAlmostEqual(stats["offset"]["p99Cm"],6)
        self.assertAlmostEqual(stats["meanTrailingCm"],3)
        self.assertAlmostEqual(summary["medianTrailingCm"],3)
        # Motion to the left. Leading 2 cm for 0.75s, trailing 1 cm for 0.25s.
        uneven = [f"{i//2*.02+(i%2)*.015},0,0,{1 if i%2==0 else -2},7,-200,0"
                  for i in range(101)]
        self.assertAlmostEqual(displacement(uneven)["meanTrailingCm"],-1.25)
        self.assertEqual(stats["movingAbove20cmMs"],0)
        separated = [f"{i/100},0,0,21,0,200,0" for i in range(201)]
        separated[100] = "1,0,0,21,0,0,0"
        far = displacement(separated)
        self.assertAlmostEqual(far["movingAbove20cmMs"],1980)
        self.assertAlmostEqual(far["longestAbove20cmMs"],990)
        for invalid in (rows[:100],rows+rows,rows+["3,0,nan,0,0,200,0"]):
            with self.assertRaises(ValueError):
                displacement(invalid)

    def test_stream_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"sample.updates"
            events = [f"{i},{t/64}" for t in range(1,641) for i in range(1,10)]
            path.write_text("\n".join(events))
            stats = streams(path,range(10),0)
            self.assertEqual(len(stats),9)
            self.assertTrue(all(s["meanHz"]==64 for s in stats.values()))
            for ids, own in ((range(9),0),(range(10),1),(range(11),0)):
                with self.assertRaises(ValueError):
                    streams(path,ids,own)

    def test_package_layout(self):
        with tempfile.TemporaryDirectory() as folder:
            game = Path(folder) / "Fracture"
            binary = game / "Binaries/Win64/Fracture.exe"
            with self.assertRaises(ValueError):
                Session(binary, 1, True)
            (game / "Content/Paks").mkdir(parents=True)
            session = Session(binary, 1, True)
            self.assertEqual(session.directory.parent, game / "Saved/Smoke")

    def test_listen_host(self):
        local = HOST._replace(owned=0)
        self.assertTrue(replicated({"server": local}, 1, True))
        self.assertFalse(replicated({"server": HOST}, 1, True))
        second = FIRST._replace(owned=1, moon_bots=4)
        dual = {"server": local._replace(players=2, moon_bots=4), "second": second}
        self.assertTrue(replicated(dual, 2, True))
        self.assertFalse(replicated(dual, 2))

    def test_unresolved_floor(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "first.log").write_text("LogNetPlayerMovement: ignoring server correction!")
            (root / "server.log").write_text("FNetGUIDCache::SupportsObject: StaticMeshComponent")
            (root / "second.log").write_text("LogInit: loaded")
            self.assertEqual(movement_warnings(root), {"server": 1, "first": 1, "second": 0})

    def test_pacing_budget(self):
        ticks = dict(hz=63, p99Ms=17, over50Ms=0)
        updates = dict(meanHz=60, p99Ms=33.3, movingSeconds=20)
        peer = dict(remoteUpdates=updates, sendBytesPerSec=dict(median=5000),
                    receiveBytesPerSec=dict(median=13000))
        report = dict(packaged=True, serverPacing=ticks, motion=dict(second=peer))
        self.assertEqual(pacing_failures(report), [])
        report.update(packaged=False)
        report["motion"]["first"] = dict(peer, remoteUpdates=dict(updates, meanHz=38))
        self.assertEqual(pacing_failures(report), ["first remote movement"])
        ticks.update(over50Ms=1)
        updates.update(p99Ms=50)
        peer.pop("sendBytesPerSec")
        self.assertEqual(len(pacing_failures(report)), 4)

    def test_motion(self):
        rows = [f"{i/4},0,{i*10},0,98,120,{(-1)**i*120},{(-1)**i*150},320,{i},{i//28},{i//36},45"
                for i in range(120)]
        self.assertEqual(motion_metrics(rows, 0)["medianPingMs"], 45)
        rates = motion_metrics([r + (",99999,99999" if i < 12 else ",30000,1200")
                                for i, r in enumerate(rows)], 0)
        self.assertEqual(rates["receiveBytesPerSec"], dict(median=30000, peak=30000))
        self.assertEqual(rates["sendBytesPerSec"]["peak"], 1200)
        for missing in (2, 6, 7, 9, 10, 11):
            broken = [row.split(",") for row in rows]
            for row in broken:
                row[missing] = "0"
            with self.assertRaises(ValueError):
                motion_metrics([",".join(row) for row in broken], 0)
        with self.assertRaises(ValueError):
            motion_metrics(rows, 1)
        with self.assertRaises(ValueError):
            motion_metrics(rows[:60], 0)
        with self.assertRaises(ValueError):
            motion_metrics(rows[::-1], 0)

    def test_correction_log(self):
        marker = 'p.NetShowCorrections = "1"'
        sample = "*** Client: Error for VaelPawn at Time=4.321 is 20.000 LocDiff(X=20)"
        self.assertEqual(correction_stats(marker)["total"], 0)
        self.assertEqual(correction_stats(marker + "\n" + sample)["above10cm"], 1)
        for text in (sample, marker + "\n*** Client: Error for unknown"):
            with self.assertRaises(ValueError):
                correction_stats(text)

    def test_match_confirmed_wave_once(self):
        lines = ["2,0,30,41,98,0,0,0,0,0,0,0,10", "2.25,0,-1300,510,98,0,0,0,320,0,0,0,10"]
        marker = 'p.NetShowCorrections = "1"'
        hit = "*** Client: Error for Vael at Time=2 is 1400.0 LocDiff() ClientLoc(X=30 Y=41 Z=98) ServerLoc(X=-1310 Y=510 Z=98)"
        log = "\n".join([marker,hit,hit])
        stats = correction_stats(log, wave_returns(lines, 0))
        self.assertEqual(stats["waveReturnsCm"], [1400])
        self.assertEqual(stats["above10cm"], 1)
        self.assertEqual(correction_stats(log, wave_returns(lines, 1))["above10cm"], 2)
        self.assertEqual(correction_stats(log.replace("X=30", "X=50"), wave_returns(lines, 0))["above10cm"], 2)

    def test_remote_updates(self):
        stream = [1+i/64 for i in range(129)]
        stats = remote_updates(stream+[-4, 9, 9, 9.1])
        self.assertEqual(stats["intervals"], 130)
        self.assertAlmostEqual(stats["movingSeconds"], 2.1)
        self.assertAlmostEqual(stats["p95Ms"], 15.625)
        self.assertAlmostEqual(stats["maxMs"], 100)
        self.assertEqual(stats["above50Ms"], 1)
        for broken in ([], [-1]*120, stream+[float('nan')], stream+[-2]):
            with self.assertRaises(ValueError):
                remote_updates(broken)

    def test_server_intervals(self):
        stamps = [i/60 for i in range(1801)]
        report = tick_report(stamps, 30)
        self.assertTrue(report["meets60Hz"])
        self.assertAlmostEqual(report["p99Ms"], 1000/60)
        stamps[-1] += .12
        report = tick_report(stamps, 30)
        self.assertFalse(report["meets60Hz"])
        self.assertEqual(report["over50Ms"], 1)
        self.assertAlmostEqual(report["worstMs"], 120+1000/60)
        for bad in ([], [0, 1], [0, 0, 31], [2, 1, 40], [0, float("nan"), 31]):
            with self.assertRaises(ValueError):
                tick_report(bad, 30)

    def test_authority_and_fill(self):
        self.assertTrue(replicated(dict(server=HOST, first=FIRST), 1))
        for wrong in (HOST._replace(authority=0), HOST._replace(players=2),
                      HOST._replace(moon_bots=4), HOST._replace(sun=6)):
            self.assertFalse(replicated(dict(server=wrong, first=FIRST), 1))
        self.assertFalse(replicated(dict(server=HOST, first=FIRST._replace(owned=1)), 1))
        self.assertFalse(replicated(dict(server=HOST, first=FIRST._replace(authority=1)), 1))

    def test_two_clients(self):
        server = HOST._replace(players=2, moon_bots=4)
        first = FIRST._replace(moon_bots=4)
        rows = dict(server=server, first=first, second=first._replace(owned=1))
        self.assertTrue(replicated(rows, 2))
        self.assertFalse(replicated(dict(rows, second=first), 2))
        self.assertFalse(replicated(dict(rows, first=first._replace(moon_score=0)), 2))
        del rows["second"]
        self.assertFalse(replicated(rows, 2))

    def test_progress_requires_hits_occupancy_and_client_score(self):
        start = dict(server=HOST._replace(moon_score=0), first=FIRST._replace(moon_score=0))
        end = dict(server=HOST, first=FIRST)
        self.assertTrue(progressed(start, end))
        self.assertFalse(progressed(start, dict(end, server=HOST._replace(active=0))))
        self.assertFalse(progressed(start, dict(end, server=HOST._replace(hits=0))))
        self.assertFalse(progressed(start, dict(end, first=start["first"])))

    def test_disconnect_reset(self):
        empty = Sample.parse("1,1,0,-1,0,0,0,0,0,0,0,0,24.5")
        self.assertTrue(replicated(dict(server=empty), 0))
        self.assertFalse(replicated(dict(server=empty._replace(sun_bots=1)), 0))
        self.assertFalse(replicated(dict(server=empty._replace(sun_score=.1)), 0))

    def test_reject_corrupt_samples(self):
        for value in ("nan", "-1", "101"):
            with self.assertRaises(ValueError):
                Sample.parse(f"1,1,1,-1,5,5,4,5,7,3,0,{value},13")

    def test_telemetry_sharing(self):
        session = Session.__new__(Session)
        session.directory = Path("logs")
        peer = Mock(pid=42)
        peer.poll.return_value = None
        session.peers = {"server": peer}
        line = "1,1,1,-1,5,5,4,5,7,3,0,4.2,13\n"
        with patch.object(Path, "read_text", side_effect=[PermissionError(), line]):
            self.assertEqual(session.collect(), {"server": HOST})
        with patch.object(Path, "read_text", side_effect=PermissionError()):
            with self.assertRaises(PermissionError):
                session.collect()

    def test_read_only_complete_rows_and_fail_on_exit(self):
        with tempfile.TemporaryDirectory() as folder:
            session = Session.__new__(Session)
            session.directory = Path(folder)
            peer = Mock(pid=42, returncode=1)
            peer.poll.return_value = None
            session.peers = {"server": peer}
            self.assertEqual(session.collect(), {})
            session.path(peer, "csv").write_text("1,1,1,-1,5,5,4,5,7,3,0,4.2,13\n1,1,")
            self.assertEqual(session.collect(), {"server": HOST})
            peer.poll.return_value = 1
            with self.assertRaises(RuntimeError):
                session.collect()


if __name__ == "__main__":
    unittest.main()
