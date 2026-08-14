from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from django.urls import reverse_lazy
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView
)

from .models import Item
from .forms import ItemForm, CommentForm, SignUpForm, ItemSearchForm


class ItemListView(ListView):
    model = Item
    template_name = 'items/item_list.html'
    context_object_name = 'items'
    paginate_by = 9

    def get_queryset(self):
        qs = Item.objects.filter(is_resolved=False)
        form = ItemSearchForm(self.request.GET or None)
        if form.is_valid():
            q = form.cleaned_data.get('q')
            category = form.cleaned_data.get('category')
            status = form.cleaned_data.get('status')
            if q:
                qs = qs.filter(
                    Q(title__icontains=q) | Q(description__icontains=q) | Q(location__icontains=q)
                )
            if category:
                qs = qs.filter(category=category)
            if status:
                qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = ItemSearchForm(self.request.GET or None)
        context['lost_count'] = Item.objects.filter(status='lost', is_resolved=False).count()
        context['found_count'] = Item.objects.filter(status='found', is_resolved=False).count()
        context['resolved_count'] = Item.objects.filter(is_resolved=True).count()
        return context


class ItemDetailView(DetailView):
    model = Item
    template_name = 'items/item_detail.html'
    context_object_name = 'item'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm()
        context['comments'] = self.object.comments.select_related('author')
        return context


@login_required
def add_comment(request, pk):
    item = get_object_or_404(Item, pk=pk)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.item = item
            comment.author = request.user
            comment.save()
            messages.success(request, 'Comment added.')
    return redirect('item_detail', pk=pk)


class ItemCreateView(LoginRequiredMixin, CreateView):
    model = Item
    form_class = ItemForm
    template_name = 'items/item_form.html'

    def form_valid(self, form):
        form.instance.reported_by = self.request.user
        messages.success(self.request, 'Your report has been posted!')
        return super().form_valid(form)


class ItemUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Item
    form_class = ItemForm
    template_name = 'items/item_form.html'

    def test_func(self):
        return self.get_object().reported_by == self.request.user

    def form_valid(self, form):
        messages.success(self.request, 'Report updated.')
        return super().form_valid(form)


class ItemDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Item
    template_name = 'items/item_confirm_delete.html'
    success_url = reverse_lazy('item_list')

    def test_func(self):
        return self.get_object().reported_by == self.request.user

    def form_valid(self, form):
        messages.success(self.request, 'Report deleted.')
        return super().form_valid(form)


@login_required
def mark_resolved(request, pk):
    item = get_object_or_404(Item, pk=pk)
    if item.reported_by != request.user:
        messages.error(request, "You can only resolve items you reported.")
        return redirect('item_detail', pk=pk)
    item.is_resolved = True
    item.resolved_at = timezone.now()
    item.claimed_by = request.user if request.POST.get('claimed_by_me') else None
    item.save()
    messages.success(request, f'"{item.title}" marked as resolved. Glad it worked out!')
    return redirect('item_detail', pk=pk)


@login_required
def my_reports(request):
    items = Item.objects.filter(reported_by=request.user)
    return render(request, 'items/my_reports.html', {'items': items})


def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your account has been created.')
            return redirect('item_list')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})
