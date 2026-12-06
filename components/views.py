from django.shortcuts import render
from django.views.generic import ListView

from components.models import Component


class ComponentsListView(ListView):
    model = Component
    template_name = 'components/components_list.html'
    context_object_name = 'components'
    paginate_by = 12

    SORT_OPTIONS = {
        'newest': '-created_at',
        'oldest': 'created_at',
        'name_asc': 'name',
        'name_desc': '-name',
    }

    def get_queryset(self):
        queryset = Component.objects.all()
        queryset = self.filter(queryset)
        queryset = self.sort(queryset)

        return queryset

    def filter(self, queryset):
        search = self.request.GET.get('search', '').strip()
        category = self.request.GET.get('category', '').strip()

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)|
                Q(description__icontains=search)|
                Q(manufacturer__icontains=search))

        if category:
            queryset = queryset.filter(category=category)

        return queryset

    def sort(self, queryset):
        sort_key = self.request.GET.get('sort', 'name_asc').strip()
        ordering = self.SORT_OPTIONS.get(sort_key, 'name').strip()

        return queryset.order_by(ordering)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['categories'] = Component.Category.choices
        context['current_search'] = self.request.GET.get('search', '').strip()
        context['selected_category'] = self.request.GET.get('category', '').strip()
        context['selected_sort'] = self.request.GET.get('sort', 'name_asc').strip()

        query_params = self.request.GET.copy()
        query_params.pop('page', None)
        context['query_string'] = query_params.urlencode()

        return context
