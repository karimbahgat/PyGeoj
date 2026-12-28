import json
import unittest

import pygeoj


class BoundingBoxTests(unittest.TestCase):
    def test_polygon_with_elevation(self):
        collection = pygeoj.new()
        ring = [(21, 3, 120), (33, 11, 400), (44, 22, 234), (21, 3, 120)]
        collection.add_feature(geometry={"type": "Polygon", "coordinates": [ring]})
        collection.update_bbox()
        self.assertEqual(collection.bbox, [21, 3, 120, 44, 22, 400])
        self.assertEqual(collection[0].geometry.bbox, (21, 3, 120, 44, 22, 400))

    def test_add_all_bboxes_without_properties(self):
        collection = pygeoj.new()
        collection.add_feature(geometry={"type": "Point", "coordinates": [2, 7, -8]})
        collection.add_feature(geometry=None)
        collection.add_all_bboxes()
        self.assertEqual(collection[0].geometry.__geo_interface__["bbox"],
                         [2, 7, -8, 2, 7, -8])
        self.assertIsNone(collection[0].properties)
        self.assertIsNone(collection[1].geometry.__geo_interface__)

    def test_point_round_trip(self):
        collection = pygeoj.new()
        collection.add_feature(geometry={"type": "Point", "coordinates": [3, 2, -4]})
        loaded = pygeoj.load(data=json.loads(collection.dumps()))
        self.assertEqual(loaded[0].geometry.bbox, [3, 2, -4, 3, 2, -4])
        self.assertEqual(loaded.bbox, [3, 2, -4, 3, 2, -4])

    def test_lines_and_multipoints(self):
        points = [(3, 5, 0), (1, 7, -8), (9, 2, 4)]
        for kind in ("LineString", "MultiPoint"):
            geometry = pygeoj.Geometry(type=kind, coordinates=points)
            self.assertEqual(geometry.bbox, (1, 2, -8, 9, 7, 4))
        lines = [points, [(0, 9, 7), (1, 4, 1)]]
        geometry = pygeoj.Geometry(type="MultiLineString", coordinates=lines)
        self.assertEqual(geometry.bbox, (0, 2, -8, 9, 9, 7))

    def test_multipolygon_includes_hole_elevations(self):
        outer = [(0, 0, 2), (9, 0, 4), (0, 9, 1), (0, 0, 2)]
        hole = [(1, 1, 3), (1, 2, -7), (2, 1, 0), (1, 1, 3)]
        other = [(12, 0, 4), (13, 0, 8), (12, 1, 6), (12, 0, 4)]
        polygons = [[outer, hole], [other]]
        geometry = pygeoj.Geometry(type="MultiPolygon", coordinates=polygons)
        self.assertEqual(geometry.bbox, (0, 0, -7, 13, 9, 8))

    def test_collection_combines_stored_and_computed_boxes(self):
        collection = pygeoj.new()
        collection.add_feature(geometry=None)
        collection.add_feature(geometry={"type": "Point", "coordinates": [2, 7, -8],
                                         "bbox": [2, 7, -8, 2, 7, -8]})
        collection.add_feature(geometry={"type": "Point", "coordinates": [5, 3, 0]})
        self.assertEqual(collection.bbox, [2, 3, -8, 5, 7, 0])

    def test_stored_box_crossing_antimeridian_keeps_corner_order(self):
        collection = pygeoj.new()
        bbox = [177, -20, -178, -16]
        collection.add_feature(geometry={"type": "MultiPoint", "bbox": bbox,
                                         "coordinates": [(177, -20), (-178, -16)]})
        self.assertEqual(collection.bbox, bbox)

    def test_mixed_dimensions_use_only_common_axes(self):
        points = [(2, 7, -8), (5, 3)]
        for order in (points, points[::-1]):
            line = pygeoj.Geometry(type="LineString", coordinates=order)
            self.assertEqual(line.bbox, (2, 3, 5, 7))
            collection = pygeoj.new()
            for point in order:
                collection.add_feature(geometry={"type": "Point", "coordinates": point})
            self.assertEqual(collection.bbox, [2, 3, 5, 7])

    def test_planar_boxes_keep_existing_types_and_order(self):
        point = pygeoj.Geometry(type="Point", coordinates=(2, 7))
        line = pygeoj.Geometry(type="LineString", coordinates=[(1, 4), (5, -2)])
        self.assertEqual(point.bbox, [2, 7, 2, 7])
        self.assertEqual(line.bbox, (1, -2, 5, 4))
        collection = pygeoj.new()
        collection.add_feature(geometry=point)
        collection.add_feature(geometry=line)
        self.assertEqual(collection.bbox, [1, -2, 5, 7])


if __name__ == "__main__":
    unittest.main()
