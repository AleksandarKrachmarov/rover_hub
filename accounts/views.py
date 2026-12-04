from django.contrib.auth import login, get_user_model
from django.contrib.auth.views import LoginView
from django.db.models import Count, Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, DetailView

from accounts.forms import CustomUserCreationForm


class RegistrationView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('core:home')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response

class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

User = get_user_model()

class CreatorsListView(ListView):
    model = User
    template_name = 'accounts/creators_list.html'
    context_object_name = 'creators'
    paginate_by = 12

    SORT_OPTIONS = {
        'username_asc': ('username',),
        'username_desc': ('-username',),
        'projects_count_asc': ('projects_count', 'username'),
        'projects_count_desc': ('-projects_count', 'username'),
    }

    def get_queryset(self):
        queryset = (User.objects.filter(projects__isnull=False)
                    .select_related('profile')
                    .prefetch_related('groups')
                    .annotate(projects_count=Count('projects', distinct=True))
                    .distinct()
        )

        search = self.request.GET.get('search', '').strip()
        if search:
            queryset = queryset.filter(
                Q(username__icontains=search)|
                Q(first_name__icontains=search)|
                Q(last_name__icontains=search))

        sort_key = self.request.GET.get('sort', 'username_asc').strip()
        ordering = self.SORT_OPTIONS.get(sort_key, ('username',))

        return queryset.order_by(*ordering)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['current_search'] = self.request.GET.get('search', '').strip()
        context['selected_sort'] = self.request.GET.get('sort', 'username_asc').strip()

        return context

class CreatorsDetailView(DetailView):
    model = User
    template_name = 'accounts/creator_detail.html'
    context_object_name = 'creator'

    def get_queryset(self):
        queryset = User.objects.select_related('profile').prefetch_related('groups')
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        creator = self.object

        context['creator_projects'] = creator.projects.order_by('-created_at')
        context['projects_count'] = context['creator_projects'].count()

        return context