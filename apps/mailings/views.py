from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.core.cache import cache
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView, TemplateView
from .models import Client, Message, Mailing, MailingAttempt


class HomeView(TemplateView):
    template_name = 'mailings/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Кешируем статистику на 5 минут
        cache_key = 'home_statistics'
        statistics = cache.get(cache_key)

        if not statistics:
            total_mailings = Mailing.objects.count()
            active_mailings = Mailing.objects.filter(status='started', is_active=True).count()
            unique_clients = Client.objects.values('email').distinct().count()

            statistics = {
                'total_mailings': total_mailings,
                'active_mailings': active_mailings,
                'unique_clients': unique_clients,
            }
            cache.set(cache_key, statistics, 300)  # 5 минут

        context['statistics'] = statistics
        return context


# Client Views
class ClientListView(LoginRequiredMixin, ListView):
    model = Client
    context_object_name = 'clients'

    def get_queryset(self):
        if self.request.user.is_staff:
            return Client.objects.all()
        return Client.objects.filter(owner=self.request.user)


class ClientCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Client
    fields = ['email', 'full_name', 'comment']
    success_url = reverse_lazy('mailings:client_list')
    success_message = 'Клиент успешно создан!'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class ClientUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Client
    fields = ['email', 'full_name', 'comment']
    success_url = reverse_lazy('mailings:client_list')
    success_message = 'Клиент успешно обновлен!'

    def get_queryset(self):
        if self.request.user.is_staff:
            return Client.objects.all()
        return Client.objects.filter(owner=self.request.user)


class ClientDeleteView(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Client
    success_url = reverse_lazy('mailings:client_list')
    success_message = 'Клиент успешно удален!'

    def get_queryset(self):
        if self.request.user.is_staff:
            return Client.objects.all()
        return Client.objects.filter(owner=self.request.user)


# Message Views (аналогично Client Views)
class MessageListView(LoginRequiredMixin, ListView):
    model = Message
    context_object_name = 'messages'

    def get_queryset(self):
        if self.request.user.is_staff:
            return Message.objects.all()
        return Message.objects.filter(owner=self.request.user)


class MessageCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Message
    fields = ['subject', 'body']
    success_url = reverse_lazy('mailings:message_list')
    success_message = 'Сообщение успешно создано!'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class MessageUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Message
    fields = ['subject', 'body']
    success_url = reverse_lazy('mailings:message_list')
    success_message = 'Сообщение успешно обновлен!'

    def get_queryset(self):
        if self.request.user.is_staff:
            return Message.objects.all()
        return Message.objects.filter(owner=self.request.user)


class MessageDeleteView(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Message
    success_url = reverse_lazy('mailings:message_list')
    success_message = 'Сообщение успешно удален!'

    def get_queryset(self):
        if self.request.user.is_staff:
            return Message.objects.all()
        return Message.objects.filter(owner=self.request.user)


# Mailing Views
class MailingListView(LoginRequiredMixin, ListView):
    model = Mailing
    context_object_name = 'mailings'

    def get_queryset(self):
        if self.request.user.is_staff:
            return Mailing.objects.all()
        return Mailing.objects.filter(owner=self.request.user)


class MailingCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Mailing
    fields = ['start_time', 'end_time', 'message', 'clients']
    success_url = reverse_lazy('mailings:mailing_list')
    success_message = 'Рассылка успешно создана!'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class MailingUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Mailing
    fields = ['start_time', 'end_time', 'message', 'clients']
    success_url = reverse_lazy('mailings:mailing_list')
    success_message = 'Рассылка успешно обновлена!'

    def get_queryset(self):
        if self.request.user.is_staff:
            return Mailing.objects.all()
        return Mailing.objects.filter(owner=self.request.user)


class MailingDeleteView(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Mailing
    success_url = reverse_lazy('mailings:mailing_list')
    success_message = 'Рассылка успешно удалена!'

    def get_queryset(self):
        if self.request.user.is_staff:
            return Mailing.objects.all()
        return Mailing.objects.filter(owner=self.request.user)


class MailingAttemptListView(LoginRequiredMixin, ListView):
    model = MailingAttempt
    context_object_name = 'attempts'

    def get_queryset(self):
        if self.request.user.is_staff:
            return MailingAttempt.objects.all()
        return MailingAttempt.objects.filter(mailing__owner=self.request.user)


class StatisticsView(LoginRequiredMixin, TemplateView):
    template_name = 'mailings/statistics.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_mailings = Mailing.objects.filter(owner=self.request.user)

        statistics = {
            'total_mailings': user_mailings.count(),
            'active_mailings': user_mailings.filter(status='started', is_active=True).count(),
            'completed_mailings': user_mailings.filter(status='completed').count(),
            'total_attempts': MailingAttempt.objects.filter(mailing__owner=self.request.user).count(),
            'successful_attempts': MailingAttempt.objects.filter(
                mailing__owner=self.request.user, status='success'
            ).count(),
            'failed_attempts': MailingAttempt.objects.filter(
                mailing__owner=self.request.user, status='failed'
            ).count(),
        }

        context['statistics'] = statistics
        return context