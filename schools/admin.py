from django.contrib import admin
from .models import Facility, School, SchoolOnboardingRequest, StudentInquiry, Vacancy


class VacancyInline(admin.TabularInline):
    model = Vacancy
    extra = 1


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = ("name", "icon_name")
    search_fields = ("name",)


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "suburb", "level", "curriculum", "tier", "is_verified")
    list_filter = ("city", "level", "curriculum", "boarding_type", "tier", "is_verified", "offers_scholarships")
    search_fields = ("name", "suburb", "city")
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ("facilities",)
    inlines = [VacancyInline]


@admin.register(StudentInquiry)
class StudentInquiryAdmin(admin.ModelAdmin):
    list_display = ("student_name", "school", "grade_applying_for", "parent_name", "parent_phone", "created_at")
    list_filter = ("school", "boarding_preference", "created_at")
    search_fields = ("student_name", "parent_name", "parent_phone")
    readonly_fields = ("created_at",)


@admin.register(SchoolOnboardingRequest)
class SchoolOnboardingRequestAdmin(admin.ModelAdmin):
    list_display = ("school_name", "city", "contact_person", "phone", "plan", "status", "created_at")
    list_filter = ("plan", "status", "city", "created_at")
    list_editable = ("status",)
    search_fields = ("school_name", "city", "contact_person", "phone")
    readonly_fields = ("created_at",)