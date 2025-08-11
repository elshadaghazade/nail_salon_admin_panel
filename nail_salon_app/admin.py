from django.contrib import admin
from unfold.admin import ModelAdmin # type: ignore
from django.utils.html import format_html
from django.db.models import F  # <-- fix
from django.http import HttpResponse
from .models import NailSalon
import csv
from typing import Any

admin.site.site_header = "Nail Salon Admin"        # top-left text next to logo
admin.site.site_title = "Nail Salon Admin Portal"  # browser tab title
admin.site.index_title = "Welcome to the Nail Salon Admin"  # index page heading

# ---------- Custom Filters ----------
class ScoreBucketFilter(admin.SimpleListFilter):
    title = "Lighthouse performance"
    parameter_name = "lh_perf_bucket"

    def lookups(self, request, model_admin): # type: ignore
        return [
            ("90+", "Excellent (≥90)"),
            ("70-89", "Good (70–89)"),
            ("50-69", "Fair (50–69)"),
            ("1-49", "Poor (1–49)"),
            ("0", "No score / 0"),
        ]

    def queryset(self, request, qs): # type: ignore
        v = self.value()
        if v == "90+":
            return qs.filter(lh_performance_score__gte=90) # type: ignore
        if v == "70-89":
            return qs.filter(lh_performance_score__gte=70, lh_performance_score__lte=89) # type: ignore
        if v == "50-69":
            return qs.filter(lh_performance_score__gte=50, lh_performance_score__lte=69) # type: ignore
        if v == "1-49":
            return qs.filter(lh_performance_score__gte=1, lh_performance_score__lte=49) # type: ignore
        if v == "0":
            return qs.filter(lh_performance_score__in=[0, None]) # type: ignore
        return qs # type: ignore


class NailnessFilter(admin.SimpleListFilter):
    title = "Is nail salon?"
    parameter_name = "nailness"

    def lookups(self, request, model_admin): # type: ignore
        return [("likely", "Likely (score > not-score)"), ("unlikely", "Unlikely")]

    def queryset(self, request, qs): # type: ignore
        if self.value() == "likely":
            return qs.filter(is_nail_salon_score__gt=F("is_not_nail_salon_score")) # type: ignore
        if self.value() == "unlikely":
            return qs.filter(is_nail_salon_score__lte=F("is_not_nail_salon_score")) # type: ignore
        return qs # type: ignore


# ---------- Actions ----------
def export_as_csv(modeladmin, request, queryset): # type: ignore
    fields = [
        "id","hostname","link","gs_title","gs_description","gs_rank","gs_global_rank","social",
        "is_nail_salon_score","is_not_nail_salon_score","lh_final_display_url",
        "lh_performance_score","lh_accessibility_score","lh_best_practices_score","lh_seo_score",
        "lh_execution_time_ms","total_execution_time_ms","cms","is_social_score","is_directory_score",
        "is_booking_score","is_brand_score","is_salon_homepage_score","is_salon_subpage_score",
        "is_http","created_at","modified_at",
    ]
    resp = HttpResponse(content_type="text/csv")
    resp["Content-Disposition"] = 'attachment; filename="nail_salons.csv"'
    w = csv.writer(resp)
    w.writerow(fields)
    for o in queryset.iterator(): # type: ignore
        row = []
        for f in fields:
            v = getattr(o, f) # type: ignore
            row.append(v) # type: ignore
        w.writerow(row) # type: ignore
    return resp
export_as_csv.short_description = "Export selected as CSV" # type: ignore


@admin.register(NailSalon)
class NailSalonAdmin(ModelAdmin): # type: ignore
    list_display = (
        "id","hostname","link_click","gs_rank","gs_global_rank","cms","perf_badge","seo_score","accessibility_score","best_practice_score","report_link",
        "nailness_delta","is_http","social","created_local","modified_local",
    )
    list_display_links = ("id", "hostname")
    list_editable = ("is_http",)
    list_filter = (
        "cms","is_http","gs_rank","gs_global_rank",
        ScoreBucketFilter, NailnessFilter,
        ("created_at", admin.DateFieldListFilter),
        ("modified_at", admin.DateFieldListFilter),
    )
    search_fields = ("hostname","link","gs_title","gs_description","social","lh_final_display_url")
    ordering = ("-created_at", "-lh_performance_score")
    date_hierarchy = "created_at"
    list_per_page = 50
    save_on_top = True
    actions = [export_as_csv] # type: ignore
    readonly_fields = ("created_local", "modified_local", "report_preview")
    fieldsets = (
        ("Identity", {"fields": ("hostname","link","social","cms","is_http")}),
        ("Google Search", {"fields": ("gs_title","gs_description","gs_rank","gs_global_rank")}),
        ("Classification", {"fields": (
            "is_nail_salon_score","is_not_nail_salon_score","is_social_score","is_directory_score",
            "is_booking_score","is_brand_score","is_salon_homepage_score","is_salon_subpage_score",
        )}),
        ("Lighthouse", {"fields": (
            "lh_final_display_url","lh_performance_score","lh_accessibility_score",
            "lh_best_practices_score","lh_seo_score","lh_execution_time_ms",
            "total_execution_time_ms","report_preview","lh_report_html",
        )}),
        ("Timestamps", {"fields": ("created_local","modified_local")}),
    )

    @admin.display(description="Link")
    def link_click(self, obj): # type: ignore
        if not obj.link: # type: ignore
            return "-"
        return format_html('<a href="{}" target="_blank" rel="noopener">open</a>', obj.link) # type: ignore

    @admin.display(description="LH Perf", ordering="lh_performance_score")
    def perf_badge(self, obj): # type: ignore
        s = obj.lh_performance_score or 0 # type: ignore
        color = "#16a34a" if s >= 90 else "#f59e0b" if s >= 70 else "#ef4444" if s >= 1 else "#6b7280"
        return format_html(
            '<span style="padding:2px 6px;border-radius:12px;background:{};color:white;font-weight:600;">{}</span>',
            color, s
        )

    @admin.display(description="LH SEO", ordering="lh_seo_score")
    def seo_score(self, obj): # type: ignore
        return obj.lh_seo_score or 0 # type: ignore
    
    @admin.display(description="LH Access", ordering="lh_accessibility_score")
    def accessibility_score(self, obj): # type: ignore
        return obj.lh_accessibility_score or 0 # type: ignore
    
    @admin.display(description="LH B.Pract.", ordering="lh_best_practices_score")
    def best_practice_score(self, obj): # type: ignore
        return obj.lh_best_practices_score or 0 # type: ignore

    @admin.display(description="Δ Nailness")
    def nailness_delta(self, obj): # type: ignore
        a = obj.is_nail_salon_score or 0.0 # type: ignore
        b = obj.is_not_nail_salon_score or 0.0 # type: ignore
        delta = round(a - b, 3) # type: ignore
        sign_str = f"{delta:+}"  # pre-format; don't use {:+} in format_html template
        color = "#16a34a" if delta > 0 else "#ef4444" if delta < 0 else "#6b7280"
        return format_html('<b style="color:{};">{}</b>', color, sign_str)

    @admin.display(description="Created")
    def created_local(self, obj): # type: ignore
        return obj.created_at # type: ignore

    @admin.display(description="Modified")
    def modified_local(self, obj): # type: ignore
        return obj.modified_at # type: ignore

    @admin.display(description="Report (preview)")
    def report_preview(self, obj): # type: ignore
        if not obj.lh_report_html: # type: ignore
            return "(empty)"
        snippet = obj.lh_report_html[:500].replace("<", "&lt;").replace(">", "&gt;") # type: ignore
        return format_html(
            '<div style="max-height:200px;overflow:auto;font-family:monospace;white-space:pre-wrap;">{}…</div>',
            snippet
        )
    
    @admin.display(description="LH Report")
    def report_link(self, obj: Any):
        if not obj.lh_report_html:
            return "-"
        url = f"/nail_salons/{obj.pk}/reports/"
        return format_html('<a href="{}" target="_blank" rel="noopener">open</a>', url)