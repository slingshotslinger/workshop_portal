from django.contrib import admin

from .models import Workshop, WorkshopProposal


@admin.register(Workshop)
class WorkshopAdmin(admin.ModelAdmin):
    list_display = ('title', 'speaker_name', 'session_date', 'venue', 'seat_limit', 'status')
    list_filter = ('status', 'session_date')
    search_fields = ('title', 'speaker_name', 'venue')


@admin.register(WorkshopProposal)
class WorkshopProposalAdmin(admin.ModelAdmin):
    list_display = ('proposed_title', 'speaker_name', 'proposed_date', 'expected_seats', 'status')
    list_filter = ('status',)
    search_fields = ('proposed_title', 'speaker_name')
