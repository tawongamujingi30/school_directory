from django.db import models
from django.utils.text import slugify


class Facility(models.Model):
    name = models.CharField(max_length=100, unique=True)
    icon_name = models.CharField(max_length=50, blank=True, help_text="Optional icon class name")

    class Meta:
        verbose_name_plural = "Facilities"
        ordering = ["name"]

    def _str_(self):
        return self.name


class School(models.Model):
    LEVEL_CHOICES = [
        ("ECD", "ECD / Nursery"),
        ("PRIMARY", "Primary School"),
        ("SECONDARY", "Secondary / High School"),
        ("COMBINED", "Combined (Primary & Secondary)"),
        ("TERTIARY", "College / Vocational"),
    ]

    BOARDING_CHOICES = [
        ("DAY", "Day School Only"),
        ("BOARDING", "Full Boarding Only"),
        ("BOTH", "Day & Boarding"),
    ]

    CURRICULUM_CHOICES = [
        ("ZIMSEC", "ZIMSEC"),
        ("CAMBRIDGE", "Cambridge"),
        ("BOTH", "ZIMSEC & Cambridge"),
        ("IB", "International Baccalaureate (IB)"),
    ]

    TIER_CHOICES = [
        ("FREE", "Free Basic Listing"),
        ("VERIFIED", "Verified School ($60/mo)"),
        ("FEATURED", "Featured Spotlight ($80/mo)"),
    ]

    # Basic Info & Location
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    tagline = models.CharField(max_length=255, blank=True)
    description = models.TextField()
    city = models.CharField(max_length=100, help_text="e.g., Harare, Bulawayo, Mutare, Gweru")
    suburb = models.CharField(max_length=100, help_text="e.g., Mount Pleasant, Suburbs, Borrowdale")
    address = models.CharField(max_length=255)

    # Academic & Boarding Classification
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default="SECONDARY")
    boarding_type = models.CharField(max_length=20, choices=BOARDING_CHOICES, default="DAY")
    curriculum = models.CharField(max_length=20, choices=CURRICULUM_CHOICES, default="ZIMSEC")

    # Fees (USD per term)
    day_fees_usd = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    boarding_fees_usd = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    application_fee_usd = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    fees_notes = models.CharField(
        max_length=255,
        blank=True,
        help_text="e.g., Includes levies & lunch; ZWL/ZiG equivalent accepted at bank rate",
    )

    # Academic Performance & Acceptance Criteria
    olevel_pass_rate = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True, help_text="Latest O-Level % pass rate"
    )
    alevel_pass_rate = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True, help_text="Latest A-Level % pass rate"
    )
    grade7_pass_rate = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True, help_text="Latest Grade 7 % pass rate"
    )
    acceptance_criteria = models.TextField(
        blank=True,
        help_text="e.g., Grade 7 pass with 10 units or better + entrance exam",
    )

    # Scholarships
    offers_scholarships = models.BooleanField(default=False)
    scholarship_details = models.TextField(
        blank=True,
        help_text="Academic, sports, or need-based bursary requirements & deadlines",
    )

    # Facilities & Media
    facilities = models.ManyToManyField(Facility, blank=True, related_name="schools")
    logo = models.ImageField(upload_to="school_logos/", null=True, blank=True)
    cover_image = models.ImageField(upload_to="school_covers/", null=True, blank=True)

    # Contact & Admissions
    admissions_email = models.EmailField(blank=True)
    phone_number = models.CharField(max_length=30)
    whatsapp_number = models.CharField(max_length=30, blank=True)
    website = models.URLField(blank=True)

    # Monetization & Verification
    tier = models.CharField(max_length=20, choices=TIER_CHOICES, default="FREE")
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-tier", "-is_verified", "name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while School.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def _str_(self):
        return f"{self.name} ({self.city})"


class Vacancy(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name="vacancies")
    grade_or_form = models.CharField(max_length=50, help_text="e.g., ECD A, Grade 1, Form 1, Lower 6 Sciences")
    academic_year = models.PositiveIntegerField(default=2027)
    term = models.CharField(max_length=30, default="Term 1")
    places_available = models.PositiveIntegerField(default=0)
    is_open = models.BooleanField(default=True)
    application_deadline = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name_plural = "Vacancies"
        ordering = ["academic_year", "grade_or_form"]

    def _str_(self):
        status = f"{self.places_available} spots" if self.is_open else "Full"
        return f"{self.school.name} - {self.grade_or_form} ({status})"


class StudentInquiry(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name="inquiries")
    parent_name = models.CharField(max_length=150)
    parent_phone = models.CharField(max_length=30)
    parent_email = models.EmailField(blank=True)
    student_name = models.CharField(max_length=150)
    grade_applying_for = models.CharField(max_length=50)
    boarding_preference = models.CharField(max_length=20, choices=School.BOARDING_CHOICES, default="DAY")
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Student Inquiries"
        ordering = ["-created_at"]

    def _str_(self):
        return f"{self.student_name} -> {self.school.name} ({self.grade_applying_for})"
        
class SchoolOnboardingRequest(models.Model):
    PLAN_CHOICES = [
        ("FREE", "Free Basic Listing ($0/mo)"),
        ("FEATURED", "Verified & Featured School ($60/mo)"),
    ]

    STATUS_CHOICES = [
        ("NEW", "New Request"),
        ("CONTACTED", "Contacted"),
        ("ONBOARDED", "Onboarded"),
        ("DECLINED", "Declined"),
    ]

    school_name = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    contact_person = models.CharField(max_length=150)
    phone = models.CharField(max_length=50)
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES, default="FEATURED")
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="NEW")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if self.city:
            self.city = self.city.strip().title()
        super().save(*args, **kwargs)

    def _str_(self):
        return f"{self.school_name} ({self.city}) — {self.get_plan_display()}"