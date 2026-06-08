from rest_framework import status
from rest_framework.test import APITestCase

from apps.resources.point_models import Point


class PointChargingPileApiTests(APITestCase):
    endpoint = '/api/v1/commands/points/'

    def test_create_charging_pile_forces_enabled_and_visible(self):
        response = self.client.post(
            self.endpoint,
            {
                'name': 'Charging Pile',
                'command': 'GO_CHARGING',
                'isActive': False,
                'isShow': False,
                'isChargingPile': True,
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('isChargingPile', response.data)
        self.assertTrue(response.data['isChargingPile'])
        self.assertTrue(response.data['isActive'])
        self.assertTrue(response.data['isShow'])

        point = Point.objects.get(command='GO_CHARGING')
        self.assertTrue(point.is_active)
        self.assertTrue(point.is_show)
        self.assertTrue(point.is_charging_pile)

    def test_update_charging_pile_keeps_enabled_and_visible_locked_on(self):
        point = Point.objects.create(
            name='Existing Charging Pile',
            command='EXISTING_CHARGING',
            is_active=True,
            is_show=True,
        )

        response = self.client.patch(
            f'{self.endpoint}{point.id}/',
            {
                'isChargingPile': True,
                'isActive': False,
                'isShow': False,
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['isChargingPile'])
        self.assertTrue(response.data['isActive'])
        self.assertTrue(response.data['isShow'])

        point.refresh_from_db()
        self.assertTrue(point.is_charging_pile)
        self.assertTrue(point.is_active)
        self.assertTrue(point.is_show)
