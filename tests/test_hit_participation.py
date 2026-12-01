import unittest

from scripts.pipeline.hit_participation import (
    build_master_indexes,
    build_participation_person,
    match_member_group,
    resolve_person,
    summarize_faculty_participation,
)


MASTER_ROWS = [
    {
        "UniID": "u1",
        "NIDN": "001",
        "Nama dengan gelar": "Dr. Dosen Satu, M.Si.",
        "Fakultas": "FT",
        "Prodi": "Program Studi Teknik Sipil",
    },
    {
        "UniID": "u2",
        "NIDN": "002",
        "Nama dengan gelar": "Dosen Dua, Ph.D.",
        "Fakultas": "FT",
        "Prodi": "Program Studi Teknik Mesin",
    },
    {
        "UniID": "u3",
        "NIDN": "003",
        "Nama dengan gelar": "Dosen Tiga, M.Kom.",
        "Fakultas": "FKI",
        "Prodi": "Program Studi Informatika",
    },
]


class HitIdentityResolutionTests(unittest.TestCase):
    def setUp(self):
        self.indexes = build_master_indexes(MASTER_ROWS, {})

    def test_identifier_match_has_priority_over_name(self):
        result = resolve_person("u1", "Nama yang berbeda", self.indexes)
        self.assertEqual(result["status"], "verified_identifier")
        self.assertEqual(result["UniID"], "u1")

    def test_unique_core_name_match_is_verified(self):
        result = resolve_person("", "Dr. Dosen Dua, Ph.D.", self.indexes)
        self.assertEqual(result["status"], "verified_name")
        self.assertEqual(result["UniID"], "u2")

    def test_ambiguous_name_is_not_verified(self):
        duplicate_rows = MASTER_ROWS + [
            {
                "UniID": "u4",
                "NIDN": "004",
                "Nama dengan gelar": "Dosen Dua, M.T.",
                "Fakultas": "FT",
                "Prodi": "Program Studi Teknik Elektro",
            }
        ]
        indexes = build_master_indexes(duplicate_rows, {})
        result = resolve_person("", "Dosen Dua", indexes)
        self.assertEqual(result["status"], "ambiguous_name")
        self.assertIsNone(result["UniID"])

    def test_hit_person_is_participation_only(self):
        person = build_participation_person(MASTER_ROWS[0], "HIT", "HIT-1", "ketua")
        self.assertTrue(person["matched"])
        self.assertTrue(person["participationEligible"])
        self.assertFalse(person["financialAttributionEligible"])
        self.assertEqual(person["fractionalValue"], 0)

    def test_member_group_requires_unique_lead_and_title_match(self):
        groups = {
            "u1-HIT_FT-Riset struktur tahan gempa...": [],
            "u1-HIT_FT-Riset material berbeda...": [],
            "u2-HIT_FT-Riset struktur tahan gempa...": [],
        }
        result = match_member_group("u1", "Riset struktur tahan gempa untuk bangunan", groups)
        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["groupId"], "u1-HIT_FT-Riset struktur tahan gempa...")

    def test_member_group_stays_ambiguous_when_two_keys_match(self):
        groups = {
            "u1-HIT_FT-Riset struktur tahan gempa...": [],
            "u1-HIT_FT-Riset struktur tahan gempa lanjutan...": [],
        }
        result = match_member_group("u1", "Riset struktur tahan gempa lanjutan untuk bangunan", groups)
        self.assertEqual(result["status"], "ambiguous")
        self.assertIsNone(result["groupId"])


class FacultyParticipationTests(unittest.TestCase):
    def test_multiple_hit_projects_count_one_lecturer_once(self):
        rows = summarize_faculty_participation(
            tracker_by_faculty={"FT": {"u1"}},
            hit_by_faculty={"FT": {"u2"}},
            master_counts={"FT": 10},
        )
        ft = rows[0]
        self.assertEqual(ft["hitLecturers"], 1)
        self.assertEqual(ft["finalUnique"], 2)

    def test_tracker_hit_overlap_is_counted_once(self):
        rows = summarize_faculty_participation(
            tracker_by_faculty={"FT": {"u1", "u2"}},
            hit_by_faculty={"FT": {"u2", "u3"}},
            master_counts={"FT": 10},
        )
        ft = rows[0]
        self.assertEqual(ft["overlap"], 1)
        self.assertEqual(ft["newFromHit"], 1)
        self.assertEqual(ft["finalUnique"], 3)

    def test_hit_only_lecturer_increases_participation(self):
        rows = summarize_faculty_participation(
            tracker_by_faculty={"FT": {"u1"}},
            hit_by_faculty={"FT": {"u2"}},
            master_counts={"FT": 4},
        )
        ft = rows[0]
        self.assertEqual(ft["oldRate"], 0.25)
        self.assertEqual(ft["newRate"], 0.5)

    def test_denominator_comes_only_from_official_master(self):
        rows = summarize_faculty_participation(
            tracker_by_faculty={"FT": {"u1"}},
            hit_by_faculty={"FT": {"u2", "pending-rsd554"}},
            master_counts={"FT": 4},
            official_ids={"u1", "u2", "u3"},
        )
        ft = rows[0]
        self.assertEqual(ft["totalMasterLecturers"], 4)
        self.assertEqual(ft["finalUnique"], 2)
        self.assertEqual(ft["newRate"], 0.5)


if __name__ == "__main__":
    unittest.main()
