from __future__ import annotations

import unittest

from reviewflow.fulltext.publisher_routes import build_publisher_route, identify_publisher


class PublisherRouteTests(unittest.TestCase):
    def test_identifies_publishers_from_doi_hint_and_host(self) -> None:
        self.assertEqual(identify_publisher("10.1002/anie.202520479"), "wiley")
        self.assertEqual(identify_publisher("10.1021/acs.chemmater.5b00001"), "acs")
        self.assertEqual(identify_publisher("10.1007/s41918-026-00279-y"), "springer")
        self.assertEqual(identify_publisher("10.1126/science.abc1234"), "aaas_science")
        self.assertEqual(identify_publisher("", landing_url="https://pubs.rsc.org/en/content/articlepdf/2026/foo"), "rsc")
        self.assertEqual(identify_publisher("10.9999/example", publisher_hint="Wiley"), "wiley")

    def test_candidate_url_generation(self) -> None:
        wiley = build_publisher_route("10.1002/anie.202520479", publisher_hint="wiley")
        self.assertTrue(any("/doi/pdf/" in url for url in wiley.candidate_urls))
        self.assertTrue(any("/doi/pdfdirect/" in url for url in wiley.candidate_urls))

        acs = build_publisher_route("10.1021/acs.chemmater.5b00001", publisher_hint="acs")
        self.assertTrue(any("/doi/pdf/" in url for url in acs.candidate_urls))

        springer = build_publisher_route("10.1007/s41918-026-00279-y", publisher_hint="springer")
        self.assertTrue(any("/content/pdf/" in url for url in springer.candidate_urls))

        generic = build_publisher_route("10.9999/example", publisher_hint="generic")
        self.assertEqual(generic.publisher, "generic")
        self.assertEqual(generic.candidate_urls, [])


if __name__ == "__main__":
    unittest.main()
