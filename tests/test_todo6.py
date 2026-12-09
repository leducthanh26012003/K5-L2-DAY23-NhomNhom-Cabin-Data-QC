"""Kiểm các ranh giới và ca hợp lệ của mặt nạ dây an toàn."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc


def rectangle(x0, y0, x1, y1):
    return [x0, y0, x1, y0, x1, y1, x0, y1]


def belt(aid, polygon, seat="S1", part="diagonal", image=1):
    return {"id": aid, "image_id": image, "category_id": 4,
            "segmentation": [polygon] if polygon else [],
            "attributes": {"seat": seat, "part": part}}


def person(aid=1, seat="S1", status="fastened", image=1):
    return {"id": aid, "image_id": image, "category_id": 1,
            "attributes": {"seat": seat, "belt": status}}


def wrist(x="5", y="5", occluded="0", outside="0"):
    return {"x": x, "y": y, "occluded": occluded, "outside": outside}


class SeatbeltMaskTest(unittest.TestCase):
    def scan(self, images, pose=None):
        lo = {"coco": {"images": [{"id": img, "width": 40, "height": 40}
                                   for img in images]},
              "anh": images, "ten_lop": {1: "person", 4: "seatbelt"},
              "pose": pose or {}}
        with patch.object(qc, "FLAGS", []):
            qc.todo6_bai2_mat_na(lo)
            return qc.FLAGS.copy()

    def test_fastened_needs_diagonal_in_same_seat_and_image(self):
        for mask in (None, belt(2, rectangle(0, 0, 9, 9), seat="S2"),
                     belt(2, rectangle(0, 0, 9, 9), part="lap"), belt(2, [])):
            with self.subTest(mask=mask):
                anns = [person()] + ([mask] if mask else [])
                self.assertEqual([r["quy_tac"] for r in self.scan({1: anns})],
                                 ["thieu_mat_na"])
        rows = self.scan({1: [person()], 2: [belt(2, rectangle(0, 0, 9, 9), image=2)]})
        self.assertEqual([(r["doi_tuong"], r["quy_tac"]) for r in rows],
                         [("1", "thieu_mat_na")])

    def test_valid_diagonal_and_non_fastened_people(self):
        for status in ("unknown", "not_fastened"):
            self.assertEqual(self.scan({1: [person(status=status)]}), [])
        self.assertEqual(self.scan({1: [person(), belt(2, rectangle(0, 0, 9, 9))]}), [])

    def test_only_visible_in_image_wrists_are_evidence(self):
        anns = [person(), belt(2, rectangle(0, 0, 9, 9))]
        cases = [wrist(occluded="1"), wrist(outside="1"), wrist(x=""),
                 wrist(x="-0.1"), wrist(x="40"), wrist(x="1000")]
        for point in cases:
            with self.subTest(point=point):
                self.assertEqual(self.scan({1: anns}, {1: {10: point}}), [])
        rows = self.scan({1: anns}, {1: {10: wrist(), 11: wrist("6", "6")}})
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["quy_tac"], "mat_na_phu_tay")
        self.assertEqual(rows[0]["vi_tri"], "ann=2;1")

    def test_polygon_not_bounding_box_and_all_components_are_used(self):
        mask = belt(2, [0, 0, 9, 0, 0, 9])
        self.assertEqual(self.scan({1: [person(), mask]}, {1: {10: wrist("8", "8")}}), [])
        mask["segmentation"].append(rectangle(20, 20, 25, 25))
        rows = self.scan({1: [person(), mask]}, {1: {11: wrist("22", "22")}})
        self.assertEqual([r["quy_tac"] for r in rows], ["mat_na_phu_tay"])

    def test_overlap_strictly_greater_than_thirty_percent(self):
        a = belt(2, rectangle(0, 0, 9, 9))  # 100 raster pixels.
        for left, expected in ((7, []), (6, ["mat_na_trung"])):
            with self.subTest(left=left):
                b = belt(3, rectangle(left, 0, left + 9, 9), part="lap")
                rows = self.scan({1: [a, b]})
                self.assertEqual([r["quy_tac"] for r in rows], expected)

    def test_overlap_uses_smaller_mask_not_iou_and_reports_pair_once(self):
        a = belt(2, rectangle(0, 0, 29, 29))
        b = belt(3, rectangle(2, 2, 5, 5))
        rows = self.scan({1: [a, b]})
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["vi_tri"], "ann=2;3")
        self.assertIn("100.0%", rows[0]["chi_tiet"])

    def test_different_images_and_empty_masks_do_not_overlap(self):
        a = belt(2, rectangle(0, 0, 9, 9))
        b = belt(3, rectangle(0, 0, 9, 9), image=2)
        self.assertEqual(self.scan({1: [a, belt(4, [])], 2: [b]}), [])


if __name__ == "__main__":
    unittest.main()
