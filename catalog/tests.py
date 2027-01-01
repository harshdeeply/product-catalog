from django.db import connection
from django.db.models import ProtectedError
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from .models import Category, Product, Tag


class ProductListTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.url = reverse('catalog:product_list')
        cls.tools = Category.objects.create(name='Tools')
        cls.lighting = Category.objects.create(name='Lighting')
        cls.cordless = Tag.objects.create(name='Cordless')
        cls.outdoor = Tag.objects.create(name='Outdoor')

        cls.drill = cls.make_product(
            'Drill', 'Compact driver with battery', cls.tools, cls.cordless
        )
        cls.saw = cls.make_product(
            'Saw', 'Battery saw for job sites', cls.tools, cls.cordless, cls.outdoor
        )
        cls.lamp = cls.make_product(
            'Lamp', 'Battery work light', cls.lighting, cls.cordless, cls.outdoor
        )
        cls.hammer = cls.make_product('Hammer', 'Steel claw hammer', cls.tools)

    @staticmethod
    def make_product(name, description, category, *tags):
        product = Product.objects.create(
            name=name, description=description, category=category
        )
        product.tags.set(tags)
        return product

    def assertResults(self, params, expected):
        response = self.client.get(self.url, params)
        self.assertEqual(response.status_code, 200)
        # Comparing lists also catches duplicate rows.
        self.assertEqual(list(response.context['products']), expected)

    def test_no_filters_lists_everything_by_name(self):
        self.assertResults({}, [self.drill, self.hammer, self.lamp, self.saw])

    def test_search_ignores_case(self):
        self.assertResults({'q': 'BATTERY'}, [self.drill, self.lamp, self.saw])

    def test_search_covers_description_not_name(self):
        self.assertResults({'q': 'drill'}, [])

    def test_blank_search_is_ignored(self):
        self.assertResults({'q': '   '}, [self.drill, self.hammer, self.lamp, self.saw])

    def test_filter_by_category(self):
        self.assertResults(
            {'category': self.tools.pk}, [self.drill, self.hammer, self.saw]
        )

    def test_filter_by_one_tag(self):
        self.assertResults({'tags': [self.outdoor.pk]}, [self.lamp, self.saw])

    def test_multiple_tags_must_all_match(self):
        self.assertResults(
            {'tags': [self.cordless.pk, self.outdoor.pk]}, [self.lamp, self.saw]
        )

    def test_match_any_needs_one_tag_and_has_no_duplicates(self):
        self.assertResults(
            {'tags': [self.cordless.pk, self.outdoor.pk], 'match': 'any'},
            [self.drill, self.lamp, self.saw],
        )

    def test_match_any_without_tags_lists_everything(self):
        self.assertResults(
            {'match': 'any'}, [self.drill, self.hammer, self.lamp, self.saw]
        )

    def test_match_any_combines_with_search_and_category(self):
        self.assertResults(
            {
                'q': 'battery',
                'category': self.tools.pk,
                'tags': [self.cordless.pk, self.outdoor.pk],
                'match': 'any',
            },
            [self.drill, self.saw],
        )

    def test_search_category_and_tags_combine(self):
        self.assertResults(
            {
                'q': 'battery',
                'category': self.tools.pk,
                'tags': [self.cordless.pk, self.outdoor.pk],
            },
            [self.saw],
        )

    def test_invalid_filters_show_an_error_and_no_results(self):
        for params in ({'category': '9999'}, {'tags': ['9999']}, {'tags': ['abc']}, {'match': 'x'}):
            with self.subTest(params=params):
                response = self.client.get(self.url, params)
                self.assertContains(response, 'errorlist')
                self.assertEqual(list(response.context['products']), [])

    def test_query_count_does_not_grow_with_products(self):
        with CaptureQueriesContext(connection) as before:
            self.client.get(self.url)
        for number in range(10):
            self.make_product(f'Extra {number}', 'Extra', self.tools, self.outdoor)
        with self.assertNumQueries(len(before)):
            self.client.get(self.url)


class CategoryTests(TestCase):
    def test_category_in_use_cannot_be_deleted(self):
        category = Category.objects.create(name='Tools')
        Product.objects.create(name='Saw', description='Hand saw', category=category)
        with self.assertRaises(ProtectedError):
            category.delete()
