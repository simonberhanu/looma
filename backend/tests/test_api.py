from datetime import UTC, date, datetime, timedelta


def today() -> date:
    return datetime.now(UTC).date()


async def test_requires_sign_in(client):
    client.cookies.clear()
    assert (await client.get("/api/v1/today")).status_code == 401


async def test_register_login_logout(client):
    body = {"email": "Sam@Example.com", "password": "correct horse", "display_name": "Sam"}
    assert (await client.post("/api/v1/auth/register", json=body)).status_code == 201
    assert (await client.post("/api/v1/auth/register", json=body)).status_code == 409
    me = (await client.get("/api/v1/auth/me")).json()
    assert me["email"] == "sam@example.com" and (me["theme"], me["appearance"]) == ("jukebox", "light")

    await client.post("/api/v1/auth/logout")
    client.cookies.clear()
    bad = await client.post("/api/v1/auth/login", json={"email": "sam@example.com", "password": "wrong"})
    assert bad.status_code == 401
    good = await client.post("/api/v1/auth/login", json={"email": "SAM@example.com", "password": "correct horse"})
    assert good.status_code == 200


async def test_today_aggregates_all_pillars(client, user):
    d = today().isoformat()
    for title, kind, minutes in [("Morning Yoga", "yoga", 30), ("Cardio", "cardio", 15)]:
        r = await client.post("/api/v1/activities", json={"log_date": d, "title": title, "kind": kind, "minutes": minutes})
        assert r.status_code == 201, r.text
    await client.post("/api/v1/meals", json={"log_date": d, "slot": "lunch", "name": "Bowl", "calories": 700, "protein_g": 50})
    planned = await client.post(
        "/api/v1/meals",
        json={"log_date": d, "slot": "snack", "name": "Yogurt", "calories": 220, "protein_g": 15, "status": "planned"},
    )
    assert (await client.put(f"/api/v1/hydration/{d}", json={"glasses": 4})).status_code == 200

    wake = datetime.combine(today(), datetime.min.time(), tzinfo=UTC) + timedelta(hours=6, minutes=26)
    sleep = await client.put(
        f"/api/v1/sleep/{d}",
        json={"bed_at": (wake - timedelta(minutes=462)).isoformat(), "wake_at": wake.isoformat(), "rested_rating": 4},
    )
    assert sleep.status_code == 200, sleep.text
    assert sleep.json()["duration_min"] == 462 and sleep.json()["quality_pct"] == 88

    data = (await client.get("/api/v1/today")).json()
    assert data["display_name"] == "Alex"
    assert data["fitness"] | {"activities": None} == {"minutes": 45, "target": 60, "activities": None}
    n = data["nutrition"]
    assert (n["calories"], n["protein_g"], n["water_glasses"]) == (700, 50, 4)
    assert [m["status"] for m in n["meals"]] == ["eaten", "planned"]
    assert data["sleep"]["session"]["quality_pct"] == 88 and len(data["sleep"]["trend"]) == 14
    assert data["streak"] == {"current": 1, "best": 1}
    assert len(data["week"]) == 7 and sum(day["is_today"] for day in data["week"]) == 1

    # Ticking off the planned snack counts it.
    meal_id = planned.json()["id"]
    assert (await client.patch(f"/api/v1/meals/{meal_id}", json={"status": "eaten"})).status_code == 200
    assert (await client.get("/api/v1/today")).json()["nutrition"]["calories"] == 920


async def test_targets_are_effective_dated(client, user):
    d = today()
    body = {"active_minutes": 45, "calories": 2000, "protein_g": 140, "water_glasses": 8, "sleep_minutes": 450, "wind_down_at": "22:00:00"}
    assert (await client.put("/api/v1/targets", json=body)).status_code == 200
    assert (await client.get("/api/v1/targets")).json()["active_minutes"] == 45
    past = (d - timedelta(days=30)).isoformat()
    # Registration created the defaults today; the change replaced today's row, so earlier days fall back to it.
    assert (await client.get(f"/api/v1/targets?date={past}")).json()["active_minutes"] == 45
    tomorrow = {**body, "active_minutes": 90, "effective_from": (d + timedelta(days=1)).isoformat()}
    await client.put("/api/v1/targets", json=tomorrow)
    assert (await client.get("/api/v1/targets")).json()["active_minutes"] == 45


async def test_insights_week(client, user):
    d = today()
    await client.post("/api/v1/activities", json={"log_date": d.isoformat(), "title": "Run", "kind": "cardio", "minutes": 70})
    week = (await client.get("/api/v1/insights/week")).json()
    assert len(week["days"]) == 7
    day = next(x for x in week["days"] if x["is_today"])
    assert day["active_minutes"] == 70 and day["goals"]["active"] is True
    assert week["summary"]["active"]["met"] >= 1 and week["summary"]["active"]["avg"] == 70.0


async def test_cannot_touch_other_users_data(client, user):
    d = today().isoformat()
    mine = await client.post("/api/v1/activities", json={"log_date": d, "title": "Walk", "kind": "walk", "minutes": 20})
    client.cookies.clear()
    other = {"email": "other@example.com", "password": "correct horse", "display_name": "Other"}
    await client.post("/api/v1/auth/register", json=other)
    assert (await client.delete(f"/api/v1/activities/{mine.json()['id']}")).status_code == 404


async def test_rejects_bad_input(client, user):
    far = (today() + timedelta(days=10)).isoformat()
    r = await client.post("/api/v1/activities", json={"log_date": far, "title": "Run", "kind": "cardio", "minutes": 30})
    assert r.status_code == 422
    r = await client.post("/api/v1/activities", json={"log_date": today().isoformat(), "title": "Run", "kind": "swim", "minutes": 30})
    assert r.status_code == 422
    d = today().isoformat()
    now = datetime.now(UTC)
    r = await client.put(f"/api/v1/sleep/{d}", json={"bed_at": now.isoformat(), "wake_at": (now - timedelta(hours=1)).isoformat()})
    assert r.status_code == 422
    assert (await client.patch("/api/v1/me", json={"timezone": "Mars/Olympus"})).status_code == 422
    assert (await client.patch("/api/v1/me", json={"appearance": "sepia"})).status_code == 422
    assert (await client.patch("/api/v1/me", json={"theme": "dark"})).status_code == 422


async def test_sign_up_keeps_chosen_appearance(client):
    client.cookies.clear()
    body = {"email": "night@example.com", "password": "correct horse", "display_name": "Nia", "appearance": "dark"}
    r = await client.post("/api/v1/auth/register", json=body)
    assert (r.json()["theme"], r.json()["appearance"]) == ("jukebox", "dark")


async def test_style_and_appearance_are_saved(client, user):
    r = await client.patch("/api/v1/me", json={"appearance": "dark"})
    assert (r.json()["theme"], r.json()["appearance"]) == ("jukebox", "dark")
    r = await client.patch("/api/v1/me", json={"theme": "classic", "appearance": "auto"})
    assert (r.json()["theme"], r.json()["appearance"]) == ("classic", "auto")
    me = (await client.get("/api/v1/auth/me")).json()
    assert (me["theme"], me["appearance"]) == ("classic", "auto")
