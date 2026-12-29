import csv, subprocess, sys, pathlib, pytest
S = pathlib.Path(__file__).parents[1] / "job-hunt-sidekick/scripts/tracker.py"

@pytest.fixture
def run(tmp_path):
    f = tmp_path / "job search" / "tracker.csv"
    def go(*a, today="2030-01-01", ok=True, stdin=None, env=None):
        p = subprocess.run([sys.executable, str(S), str(f), "--today", today, *a], capture_output=True, text=True, encoding="utf-8", input=stdin, env=env)
        assert (p.returncode == 0) == ok, p.stdout + p.stderr
        return p.stdout + p.stderr
    go.file = f
    go("init")
    return go

A = ("--company", "Acme Ltd", "--role", "Staff Nurse")
def rows(run): return list(csv.DictReader(open(run.file, encoding="utf-8-sig")))

def test_init_never_overwrites(run):
    run("add", *A); assert "left alone" in run("init", ok=False); assert len(rows(run)) == 1

def test_duplicate_is_caught_across_spelling(run):
    run("add", *A)
    assert "Already" in run("add", "--company", "ACME, Limited", "--role", "staff  nurse", ok=False)
    assert "Found" in run("check", "--company", "acme")
    assert "New" in run("check", "--company", "Acme Foods")

def test_company_named_only_by_legal_word(run):
    run("add", "--company", "Limited", "--role", "x"); assert "New" in run("check", "--company", "LLC")

def test_non_latin_names_stay_distinct(run):
    run("add", "--company", "東京", "--role", "看護師")
    assert "New" in run("check", "--company", "大阪"); assert "Found" in run("check", "--company", "東京")

def test_empty_company_refused(run): run("add", "--company", " ", "--role", "x", ok=False)

def test_same_company_other_role_warns(run):
    run("add", *A, "--status", "applied")
    assert "already in progress" in run("add", "--company", "Acme", "--role", "Ward Manager")

def test_followup_timing_and_cap(run):
    run("add", *A, "--status", "applied")
    assert "Nothing" in run("due", today="2030-01-10")
    assert "FOLLOW UP, quiet 10" in run("due", today="2030-01-11")
    run("followup", *A, today="2030-01-11")
    assert "Nothing" in run("due", today="2030-01-20")
    run("followup", *A, today="2030-01-21")
    assert "Leave it" in run("followup", *A, today="2030-02-05", ok=False)
    assert "ASK ABOUT CLOSING" in run("due", today="2030-02-05")

def test_no_followup_before_applying(run):
    run("add", *A, "--status", "drafted"); run("followup", *A, ok=False)
    assert "Nothing" in run("due", today="2031-01-01")

def test_deadlines(run):
    run("add", *A, "--deadline", "2030-01-05")
    assert "in 4 days" in run("due"); assert "PASSED" in run("due", today="2030-01-06")
    run("update", *A, "--deadline", "soon", ok=False)

def test_applied_date_kept_and_closed_stays_closed(run):
    run("add", *A); run("update", *A, "--status", "applied", today="2030-01-02")
    run("update", *A, "--status", "interview", "--next-step", "call Friday", today="2030-01-09")
    assert rows(run)[0]["date_applied"] == "2030-01-02"
    assert "call Friday" in run("due")
    run("update", *A, "--status", "rejected")
    run("update", *A, "--status", "applied", ok=False); run("update", *A, "--status", "applied", "--reopen")

def test_formula_and_newlines_from_postings(run):
    run("add", "--company", "=HYPERLINK(1)", "--role", "a\nb", "--note", "x")
    r = rows(run)[0]; assert r["company"].startswith("'=") and r["role"] == "a b"
    assert "Found" in run("check", "--company", "=HYPERLINK(1)")

def test_extra_columns_survive(run):
    run("add", *A); t = run.file.read_text(encoding="utf-8-sig").splitlines()
    run.file.write_text("\n".join([t[0] + ",mine", t[1] + ",keep"]) + "\n")
    run("update", *A, "--status", "applied"); assert rows(run)[0]["mine"] == "keep"

def test_broken_row_stops_without_damage(run):
    run("add", *A); before = run.file.read_text() + "a,b" + "," * 20 + "z\n"
    run.file.write_text(before); run("update", *A, "--status", "applied", ok=False)
    assert run.file.read_text() == before

def test_wrong_file(run): run.file.write_text("a,b\n1,2\n"); run("summary", ok=False)

def test_interview_in_applied_next_step_shows(run):
    run("add", *A, "--status", "applied", "--next-step", "send test"); assert "send test" in run("due")

def test_deadline_after_applying_shows_with_next_step(run):
    run("add", *A, "--status", "applied", "--deadline", "2030-01-03")
    assert "Nothing" in run("due")  # the advert closing no longer matters
    run("update", *A, "--next-step", "written test", "--deadline", "2030-01-02")
    out = run("due"); assert "DEADLINE in 1" in out and "written test" in out
    run("update", *A, "--status", "interview"); assert "DEADLINE in 1" in run("due")

def test_note_does_not_reset_the_quiet_clock_but_a_reply_does(run):
    run("add", *A, "--status", "applied", "--next-step", "wait")
    run("update", *A, "--note", "looked again", today="2030-01-09")
    out = run("due", today="2030-01-11"); assert "FOLLOW UP, quiet 10" in out and "NEXT STEP" in out
    run("update", *A, "--heard", today="2030-01-11"); assert "FOLLOW UP" not in run("due", today="2030-01-12")

def test_symbols_keep_roles_apart(run):
    run("add", "--company", "A", "--role", "C++ Developer"); run("add", "--company", "A", "--role", "C# Developer")

def test_second_opening_same_title(run):
    run("add", *A, "--link", "https://x/1")
    assert "--allow-duplicate" in run("add", *A, "--link", "https://x/2", ok=False)
    run("add", *A, "--link", "https://x/2", "--allow-duplicate")
    run("add", *A, "--link", "https://x/2", "--allow-duplicate", ok=False)
    run("update", *A, "--status", "applied", ok=False)
    run("update", *A, "--status", "applied", "--link", "https://x/2")
    assert [r["status"] for r in rows(run)] == ["shortlisted", "applied"]
    run("followup", *A, "--link", "https://x/2")

def test_json_input_with_shell_text(run, tmp_path):
    import json
    bad = {"company": "O'Neil & \"Co\" $(touch pwned)", "role": "-Children's Nurse `id`", "next_step": "x"}
    run("add", "--json", "-", stdin=json.dumps(bad))
    j = tmp_path / "j.json"; j.write_text(json.dumps(bad), encoding="utf-8")
    assert "Not a field" in run("check", "--json", str(j), ok=False)
    del bad["next_step"]; j.write_text(json.dumps(bad), encoding="utf-8"); assert "Found" in run("check", "--json", str(j))
    run("add", "--json", "-", stdin='{"status": "applied"}', ok=False); run("add", "--json", "-", stdin="[1]", ok=False)
    run("add", "--json", "-", stdin="{", ok=False); run("add", "--role", "x", ok=False)

def test_parallel_adds_all_land(run):
    ps = [subprocess.Popen([sys.executable, str(S), str(run.file), "add", "--company", f"C{i}", "--role", "r"], stdout=subprocess.PIPE) for i in range(20)]
    assert all(p.wait() == 0 for p in ps); assert len(rows(run)) == 20
    assert not list(run.file.parent.glob("*.lock")) and not list(run.file.parent.glob("*.tmp"))

def test_narrow_console_encoding(run):
    import os
    run("add", "--company", "東京", "--role", "x", env={**os.environ, "PYTHONIOENCODING": "cp1252"}); assert len(rows(run)) == 1

def test_spreadsheet_resave(run):
    run("add", *A, "--status", "applied"); t = run.file.read_text(encoding="utf-8-sig").replace(",", ";").replace(";applied;", ";Applied;")
    run.file.write_text("\ufeff" + t, encoding="utf-8")
    assert "FOLLOW UP" in run("due", today="2030-03-01"); run("followup", *A)

def test_old_tracker_without_last_contact(run):
    run.file.write_text("company,role,status,date_applied,last_update\nAcme,Staff Nurse,applied,2030-01-01,2030-01-09\n")
    assert "quiet 10" in run("due", today="2030-01-11")

def test_help_shows_examples(run):
    out = subprocess.run([sys.executable, str(S), "--help"], capture_output=True, text=True).stdout
    assert "--today 2030-01-31 due" in out and "--json" in out

def test_marks_that_change_the_word(run):
    for a, b in (("किम", "काम"), ("กิน", "กัน"), ("ガス", "カス")):
        run("add", "--company", a, "--role", "x"); assert "New" in run("check", "--company", b)
    run("add", "--company", "Société Générale", "--role", "x"); assert "Found" in run("check", "--company", "SOCIETE GENERALE")

def test_control_characters_and_status_in_json(run):
    import json
    run("add", "--json", "-", stdin=json.dumps({"company": "A\u0000B\u001b[31m", "role": "r", "status": "applied"}))
    assert "\x00" not in run.file.read_text(encoding="utf-8-sig"); assert rows(run)[0]["status"] == "applied"
    run("add", "--json", "-", stdin='{"company":"Z","role":"r","status":"nope"}', ok=False)

def test_applying_clears_the_advert_deadline(run):
    run("add", *A, "--deadline", "2030-01-02", "--next-step", "tailor CV")
    run("update", *A, "--status", "applied"); assert "Nothing" in run("due", today="2030-01-05")

def test_reapplying_starts_fresh(run):
    run("add", *A, "--status", "applied"); run("followup", *A); run("followup", *A); run("update", *A, "--status", "rejected")
    run("update", *A, "--status", "applied", "--reopen", today="2030-06-01")
    assert rows(run)[0]["date_applied"] == "2030-06-01"; run("followup", *A, today="2030-06-20")

def test_blank_rows_and_wrong_encoding(run):
    run("add", *A); run.file.write_text(run.file.read_text(encoding="utf-8-sig") + "," * 16 + "\n", encoding="utf-8")
    assert "1 roles" in run("summary")
    run.file.write_bytes("company,role,status\nSoci\u00e9t\u00e9,x,applied\n".encode("cp1252")); assert "CSV UTF-8" in run("due", ok=False)
