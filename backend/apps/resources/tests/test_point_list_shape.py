"""Regression tests for `/api/v1/commands/points/` response shape.

Goal: `?all=true` MUST return the same wrapper shape as the default
paginated call so that the frontend `PointListResponse` type stays valid
across both branches.
"""
from rest_framework import status
from rest_framework.test import APITestCase

from apps.resources.point_models import Point


WRAPPER_KEYS = {'count', 'next', 'previous', 'results'}


class PointListShapeTests(APITestCase):
    def setUp(self):
        Point.objects.create(name='Hall Screen', command='WELCOME_SCENE', is_active=True, is_show=True)
        Point.objects.create(name='Charging Pile', command='GO_CHARGING', is_active=True, is_show=True)

    def test_list_without_query_returns_paginated_wrapper(self):
        response = self.client.get('/api/v1/commands/points/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, dict)
        self.assertEqual(set(response.data.keys()), WRAPPER_KEYS)
        self.assertEqual(response.data['count'], 2)
        self.assertEqual(len(response.data['results']), 2)

    def test_list_with_all_true_returns_same_wrapper_shape(self):
        response = self.client.get('/api/v1/commands/points/?all=true')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # The contract: ?all=true MUST keep the wrapper, just with all rows
        # in `results` and pagination cursors null.
        self.assertIsInstance(
            response.data, dict,
            msg=f'?all=true should return wrapper dict, got {type(response.data).__name__}',
        )
        self.assertEqual(set(response.data.keys()), WRAPPER_KEYS)
        self.assertEqual(response.data['count'], 2)
        self.assertIsNone(response.data['next'])
        self.assertIsNone(response.data['previous'])
        self.assertEqual(len(response.data['results']), 2)

    def test_all_true_results_include_charging_pile_boolean(self):
        response = self.client.get('/api/v1/commands/points/?all=true')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['results'])
        for row in response.data['results']:
            self.assertIn('isChargingPile', row)
            self.assertIsInstance(row['isChargingPile'], bool)

    def test_list_with_all_true_aliases_yes_and_1_share_wrapper(self):
        for truthy in ('1', 'yes', 'TRUE'):
            with self.subTest(truthy=truthy):
                response = self.client.get(f'/api/v1/commands/points/?all={truthy}')
                self.assertEqual(response.status_code, status.HTTP_200_OK)
                self.assertIsInstance(response.data, dict)
                self.assertEqual(set(response.data.keys()), WRAPPER_KEYS)

    def test_all_true_results_match_unpaged_no_query_results(self):
        no_query = self.client.get('/api/v1/commands/points/').data
        with_all = self.client.get('/api/v1/commands/points/?all=true').data

        # Both branches must yield identical row payloads (in `results`),
        # only the wrapper meta (count/next/previous) is allowed to differ.
        self.assertEqual(no_query['results'], with_all['results'])
