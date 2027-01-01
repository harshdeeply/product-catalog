from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class ProductQuerySet(models.QuerySet):
    """Chainable product filters. An empty argument leaves the queryset unchanged."""

    def search(self, text):
        """Match products whose description contains the text, ignoring case."""
        if not text:
            return self
        return self.filter(description__icontains=text)

    def in_category(self, category):
        if category is None:
            return self
        return self.filter(category=category)

    def with_tags(self, tags, match_any=False):
        """Match products that have all of the given tags, or at least one of them."""
        if not tags:
            return self
        if match_any:
            # The join returns a row per matching tag, so remove the duplicates.
            return self.filter(tags__in=tags).distinct()
        queryset = self
        # Each filter() call gets its own join, so each tag can match a different
        # row of the tag table.
        for tag in tags:
            queryset = queryset.filter(tags=tag)
        return queryset

    def with_related(self):
        """Load categories and tags up front to avoid a query per product."""
        return self.select_related('category').prefetch_related('tags')


class Product(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    # PROTECT stops a category from being deleted while products still use it.
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name='products'
    )
    tags = models.ManyToManyField(Tag, related_name='products', blank=True)

    objects = ProductQuerySet.as_manager()

    class Meta:
        ordering = ['name', 'pk']

    def __str__(self):
        return self.name
