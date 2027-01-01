from django.shortcuts import render
from django.views.decorators.http import require_safe

from .forms import ProductFilterForm
from .models import Product


@require_safe
def product_list(request):
    """List products, narrowed by any combination of search, category and tags."""
    form = ProductFilterForm(request.GET)
    if form.is_valid():
        products = (
            Product.objects.search(form.cleaned_data['q'])
            .in_category(form.cleaned_data['category'])
            .with_tags(
                form.cleaned_data['tags'],
                match_any=form.cleaned_data['match'] == 'any',
            )
            .with_related()
        )
    else:
        # Show the form errors rather than results that ignore a bad filter.
        products = Product.objects.none()
    return render(
        request, 'catalog/product_list.html', {'form': form, 'products': products}
    )
