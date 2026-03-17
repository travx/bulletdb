"""Tests for the BulletDB library."""

import pytest
from bulletdb import BulletDB, Bullet


@pytest.fixture(scope="module")
def db():
    return BulletDB()


# ------------------------------------------------------------------
# Smoke / loading
# ------------------------------------------------------------------

class TestLoading:
    def test_loads_without_error(self, db):
        assert db is not None

    def test_has_bullets(self, db):
        assert len(db.bullets) > 50

    def test_version_string(self, db):
        assert db.version == "1.0.0"

    def test_manufacturers_not_empty(self, db):
        assert len(db.manufacturers) > 0

    def test_calibers_not_empty(self, db):
        assert len(db.calibers) > 0

    def test_manufacturers_are_sorted(self, db):
        mfgs = db.manufacturers
        assert mfgs == sorted(mfgs)

    def test_calibers_are_sorted(self, db):
        cals = db.calibers
        assert cals == sorted(cals)

    def test_all_bullets_are_bullet_instances(self, db):
        for b in db.bullets:
            assert isinstance(b, Bullet)


# ------------------------------------------------------------------
# get()
# ------------------------------------------------------------------

class TestGet:
    def test_get_known_id(self, db):
        b = db.get(15)
        assert b is not None
        assert b.manufacturer == "Sierra"
        assert b.weight_gr == 175
        assert abs(b.bc_g1 - 0.505) < 0.001

    def test_get_unknown_id_returns_none(self, db):
        assert db.get(999999) is None

    def test_get_returns_bullet(self, db):
        b = db.get(1)
        assert isinstance(b, Bullet)


# ------------------------------------------------------------------
# search()
# ------------------------------------------------------------------

class TestSearch:
    def test_search_by_manufacturer(self, db):
        results = db.search(manufacturer="Sierra")
        assert len(results) > 0
        assert all(b.manufacturer == "Sierra" for b in results)

    def test_search_manufacturer_case_insensitive(self, db):
        r1 = db.search(manufacturer="sierra")
        r2 = db.search(manufacturer="SIERRA")
        assert len(r1) == len(r2) > 0

    def test_search_by_caliber(self, db):
        results = db.search(caliber="6.5mm")
        assert len(results) > 0
        assert all("6.5" in b.caliber for b in results)

    def test_search_by_308(self, db):
        results = db.search(caliber=".308")
        assert len(results) > 0
        assert all(".308" in b.caliber for b in results)

    def test_search_by_min_bc_g1(self, db):
        results = db.search(min_bc_g1=0.600)
        assert len(results) > 0
        assert all(b.bc_g1 >= 0.600 for b in results)

    def test_search_by_max_bc_g1(self, db):
        results = db.search(max_bc_g1=0.250)
        assert len(results) > 0
        assert all(b.bc_g1 <= 0.250 for b in results)

    def test_search_by_bc_g1_range(self, db):
        results = db.search(min_bc_g1=0.400, max_bc_g1=0.500)
        assert all(0.400 <= b.bc_g1 <= 0.500 for b in results)

    def test_search_by_weight_range(self, db):
        results = db.search(min_weight_gr=168, max_weight_gr=175)
        assert len(results) > 0
        assert all(168 <= b.weight_gr <= 175 for b in results)

    def test_search_by_type(self, db):
        results = db.search(bullet_type="ELD")
        assert len(results) > 0
        assert all("ELD" in b.type for b in results)

    def test_search_combined_filters(self, db):
        results = db.search(manufacturer="Hornady", caliber="6.5mm", min_bc_g1=0.55)
        assert len(results) > 0
        for b in results:
            assert b.manufacturer == "Hornady"
            assert "6.5" in b.caliber
            assert b.bc_g1 >= 0.55

    def test_search_free_text(self, db):
        results = db.search(query="Palma")
        assert len(results) > 0
        assert any("Palma" in (b.notes or "") for b in results)

    def test_search_no_match_returns_empty(self, db):
        results = db.search(manufacturer="NonexistentMfg12345")
        assert results == []

    def test_search_results_sorted(self, db):
        results = db.search(manufacturer="Sierra")
        calibers = [b.caliber for b in results]
        weights = [b.weight_gr for b in results]
        # Within same caliber, weights should be ascending
        for i in range(len(results) - 1):
            if calibers[i] == calibers[i + 1]:
                assert weights[i] <= weights[i + 1]

    def test_search_g7_filter(self, db):
        results = db.search(min_bc_g7=0.300)
        assert len(results) > 0
        assert all(b.bc_g7 is not None and b.bc_g7 >= 0.300 for b in results)


# ------------------------------------------------------------------
# top_bc()
# ------------------------------------------------------------------

class TestTopBC:
    def test_top_bc_g1_returns_results(self, db):
        results = db.top_bc(model="g1", n=5)
        assert len(results) == 5

    def test_top_bc_g1_is_descending(self, db):
        results = db.top_bc(model="g1", n=10)
        bcs = [b.bc_g1 for b in results]
        assert bcs == sorted(bcs, reverse=True)

    def test_top_bc_g7_is_descending(self, db):
        results = db.top_bc(model="g7", n=10)
        bcs = [b.bc_g7 for b in results]
        assert bcs == sorted(bcs, reverse=True)

    def test_top_bc_with_caliber_filter(self, db):
        results = db.top_bc(caliber=".308", model="g1", n=5)
        assert len(results) > 0
        assert all(".308" in b.caliber for b in results)

    def test_top_bc_high_bc_bullets_at_top(self, db):
        results = db.top_bc(model="g1", n=1)
        assert results[0].bc_g1 > 0.700


# ------------------------------------------------------------------
# Bullet model
# ------------------------------------------------------------------

class TestBulletModel:
    def test_str_representation(self, db):
        b = db.get(15)
        s = str(b)
        assert "Sierra" in s
        assert "175" in s
        assert "G1=" in s
        assert "G7=" in s

    def test_as_dict(self, db):
        b = db.get(15)
        d = b.as_dict()
        assert d["manufacturer"] == "Sierra"
        assert d["weight_gr"] == 175
        assert d["bc_g1"] == b.bc_g1
        assert set(d.keys()) == {
            "id", "manufacturer", "name", "caliber", "diameter_in",
            "weight_gr", "type", "bc_g1", "bc_g7", "length_in", "notes",
        }

    def test_bullet_with_null_bc_g7(self, db):
        results = db.search(manufacturer="Sierra", caliber=".224")
        b = results[0]
        s = str(b)
        assert "N/A" in s
