import os
import tempfile
from concurrent.futures import ThreadPoolExecutor

from django.test import SimpleTestCase
from lxml import etree as ET

from generator.utils.parse_xml import json_from_file, xml_to_json


def write_xml(depth, breadth):
    """A tree with a predictable number of elements."""

    def branch(level):
        if level == 0:
            return '<Leaf/>'
        return f'<Node>{"".join(branch(level - 1) for _ in range(breadth))}</Node>'

    handle = tempfile.NamedTemporaryFile('w', suffix='.xml', delete=False)
    handle.write(f'<HTML>{branch(depth)}</HTML>')
    handle.close()
    return handle.name


def ids_of(component):
    yield component['id']
    for child in component.get('children', []):
        yield from ids_of(child)


class ParseXmlTests(SimpleTestCase):
    def setUp(self):
        self.path = write_xml(depth=3, breadth=3)
        self.addCleanup(os.remove, self.path)

    def test_ids_are_unique_within_one_parse(self):
        data, _ = json_from_file(self.path)
        ids = list(ids_of(data))
        self.assertEqual(len(ids), len(set(ids)))

    def test_ids_start_at_one_and_are_contiguous(self):
        data, max_id = json_from_file(self.path)
        ids = sorted(int(i) for i in ids_of(data))
        self.assertEqual(ids, list(range(1, len(ids) + 1)))
        self.assertEqual(max_id, len(ids))

    def test_repeated_parses_are_identical(self):
        first, first_max = json_from_file(self.path)
        second, second_max = json_from_file(self.path)
        self.assertEqual(list(ids_of(first)), list(ids_of(second)))
        self.assertEqual(first_max, second_max)

    def test_counter_is_not_shared_between_concurrent_parses(self):
        """Fails before the fix: a module-level counter interleaves across threads."""
        expected, expected_max = json_from_file(self.path)
        expected_ids = list(ids_of(expected))

        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda _: json_from_file(self.path), range(64)))

        for data, max_id in results:
            self.assertEqual(list(ids_of(data)), expected_ids)
            self.assertEqual(max_id, expected_max)

    def test_concurrent_parses_of_different_trees_do_not_interfere(self):
        other = write_xml(depth=2, breadth=4)
        self.addCleanup(os.remove, other)
        want = {p: json_from_file(p) for p in (self.path, other)}

        def parse(path):
            return path, json_from_file(path)

        with ThreadPoolExecutor(max_workers=8) as pool:
            for path, (data, max_id) in pool.map(parse, [self.path, other] * 32):
                self.assertEqual(list(ids_of(data)), list(ids_of(want[path][0])))
                self.assertEqual(max_id, want[path][1])

    def test_xml_to_json_defaults_to_its_own_counter(self):
        root = ET.fromstring('<HTML><A/><B/></HTML>')
        first = xml_to_json(root)
        second = xml_to_json(root)
        self.assertEqual(list(ids_of(first)), list(ids_of(second)))
