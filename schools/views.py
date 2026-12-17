import re

from django.db.models import Case, IntegerField, Q, Value, When
from django.shortcuts import get_object_or_404, redirect, render

from .models import Facility, School, SchoolOnboardingRequest, StudentInquiry


def _clean_whatsapp(number):
    digits = re.sub(r"\D", "", number or "")
    if digits.startswith("0") and len(digits) == 10:
        digits = "263" + digits[1:]
    return digits


def school_list(request):
    qs = School.objects.prefetch_related("facilities", "vacancies").annotate(
        tier_rank=Case(
            When(tier="FEATURED", then=Value(1)),
            When(tier="VERIFIED", then=Value(2)),
            default=Value(3),
            output_field=IntegerField(),
        )
    )

    q = request.GET.get("q", "").strip()
    city = request.GET.get("city", "").strip()
    level = request.GET.get("level", "").strip()
    curriculum = request.GET.get("curriculum", "").strip()
    boarding_type = request.GET.get("boarding_type", "").strip()
    tier = request.GET.get("tier", "").strip()
    scholarships = request.GET.get("scholarships", "").strip()

    if q:
        qs = qs.filter(
            Q(name__icontains=q)
            | Q(suburb__icontains=q)
            | Q(city__icontains=q)
            | Q(tagline__icontains=q)
            | Q(description__icontains=q)
        )
    if city:
        qs = qs.filter(city__iexact=city)
    if level:
        qs = qs.filter(level=level)
    if curriculum:
        qs = qs.filter(curriculum=curriculum)
    if boarding_type:
        qs = qs.filter(boarding_type=boarding_type)
    if tier:
        qs = qs.filter(tier=tier)
    if scholarships == "1":
        qs = qs.filter(offers_scholarships=True)

    schools = list(qs.order_by("tier_rank", "-is_verified", "name"))
    for s in schools:
        s.whatsapp_clean = _clean_whatsapp(s.whatsapp_number)

    cities = (
        School.objects.values_list("city", flat=True)
        .distinct()
        .order_by("city")
    )

    context = {
        "schools": schools,
        "cities": cities,
        "facilities": Facility.objects.all(),
        "level_choices": School.LEVEL_CHOICES,
        "curriculum_choices": School.CURRICULUM_CHOICES,
        "boarding_choices": School.BOARDING_CHOICES,
        "tier_choices": School.TIER_CHOICES,
        "filters": {
            "q": q,
            "city": city,
            "level": level,
            "curriculum": curriculum,
            "boarding_type": boarding_type,
            "tier": tier,
            "scholarships": scholarships,
        },
    }
    return render(request, "schools/school_list.html", context)


def school_detail(request, slug):
    school = get_object_or_404(
        School.objects.prefetch_related("facilities", "vacancies"),
        slug=slug,
    )
    school.whatsapp_clean = _clean_whatsapp(school.whatsapp_number)
    inquiry_sent = False

    if request.method == "POST":
        parent_name = request.POST.get("parent_name", "").strip()
        parent_phone = request.POST.get("parent_phone", "").strip()
        parent_email = request.POST.get("parent_email", "").strip()
        student_name = request.POST.get("student_name", "").strip()
        grade_applying_for = request.POST.get("grade_applying_for", "").strip()
        boarding_preference = request.POST.get("boarding_preference", "DAY").strip()
        message = request.POST.get("message", "").strip()

        if parent_name and parent_phone and student_name and grade_applying_for:
            StudentInquiry.objects.create(
                school=school,
                parent_name=parent_name,
                parent_phone=parent_phone,
                parent_email=parent_email,
                student_name=student_name,
                grade_applying_for=grade_applying_for,
                boarding_preference=boarding_preference,
                message=message,
            )
            return redirect(f"{request.path}?sent=1#inquiry-form")

    if request.GET.get("sent") == "1":
        inquiry_sent = True

    open_vacancies = school.vacancies.filter(is_open=True)

    return render(
        request,
        "schools/school_detail.html",
        {
            "school": school,
            "open_vacancies": open_vacancies,
            "boarding_choices": School.BOARDING_CHOICES,
            "inquiry_sent": inquiry_sent,
        },
    )


def list_your_school(request):
    submitted = request.GET.get("submitted") == "1"
    if request.method == "POST":
        school_name = request.POST.get("school_name", "").strip()
        city = request.POST.get("city", "").strip()
        contact_person = request.POST.get("contact_person", "").strip()
        phone = request.POST.get("phone", "").strip()
        plan = request.POST.get("plan", "FEATURED").strip()
        notes = request.POST.get("notes", "").strip()

        if plan not in {"FREE", "FEATURED"}:
            plan = "FEATURED"

        if school_name and city and contact_person and phone:
            SchoolOnboardingRequest.objects.create(
                school_name=school_name,
                city=city,
                contact_person=contact_person,
                phone=phone,
                plan=plan,
                notes=notes,
            )
            return redirect(f"{request.path}?submitted=1#signup-form")

    return render(request, "schools/list_your_school.html", {"submitted": submitted})