from agent_reviewer.reviewers import ComplexityReviewer, SecretReviewer, TodoReviewer


def test_secret_reviewer_flags_real_credentials():
    src = 'password = "hunter2secret"\nAWS = "AKIA1234567890ABCDEF"\n'
    findings = SecretReviewer().review("config.py", src)
    assert len(findings) == 2
    assert all(f.severity == "critical" for f in findings)


def test_secret_reviewer_ignores_placeholders_and_env():
    src = 'api_key = "your_api_key_here"\ntoken = os.environ["TOKEN"]\n'
    assert SecretReviewer().review("config.py", src) == []


def test_todo_reviewer_severity():
    src = "# TODO: tidy this up\n# FIXME urgent bug\n"
    findings = {f.message.split()[0]: f.severity for f in TodoReviewer().review("a.py", src)}
    assert findings["TODO"] == "low"
    assert findings["FIXME"] == "medium"


def test_complexity_reviewer_flags_long_function():
    src = "def big():\n" + "\n".join("    x = 1" for _ in range(70))
    findings = ComplexityReviewer().review("m.py", src)
    assert len(findings) == 1 and "big" in findings[0].message


def test_complexity_reviewer_ignores_short_and_non_python():
    short = "def small():\n    return 1\n"
    assert ComplexityReviewer().review("m.py", short) == []
    assert ComplexityReviewer().review("notes.txt", "def big(): pass") == []
