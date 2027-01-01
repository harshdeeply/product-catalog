from django import forms

from .models import Category, Tag


class ProductFilterForm(forms.Form):
    """Validates the search and filter values from the query string."""

    q = forms.CharField(label='Description contains', required=False, max_length=200)
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(), required=False, empty_label='All categories'
    )
    tags = forms.ModelMultipleChoiceField(
        label='Tags (match all)',
        queryset=Tag.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )
