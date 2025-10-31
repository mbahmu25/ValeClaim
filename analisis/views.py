import geopandas as gpd
from django.http import JsonResponse
import pandas as pd
from django.contrib import messages
import tempfile, os, zipfile, json
from shapely.geometry import mapping
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db.models import Q
from .models import *

class DashboardView(ListView):
    template_name = 'land_management/dashboard.html'
    context_object_name = 'stats'
    
    def get_queryset(self):
        return {
            'total_parcels': Parcel.objects.count(),
            'total_claims': Claim.objects.count(),
            'total_stakeholders': Stakeholder.objects.count(),
            'active_mediations': Mediasi.objects.filter(tanggal_selesai__isnull=True).count(),
        }

class ParcelListView(ListView):
    model = Parcel
    template_name = 'land_management/parcel_list.html'
    context_object_name = 'parcels'
    paginate_by = 20

class ParcelDetailView(DetailView):
    model = Parcel
    template_name = 'land_management/parcel_detail.html'
    context_object_name = 'parcel'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['claims'] = Claim.objects.filter(id_parcel=self.object)
        context['status_lahan'] = StatusLahan.objects.filter(id_parcel=self.object)
        context['komplains'] = Komplain.objects.filter(id_parcel=self.object)
        return context

class ParcelCreateView(CreateView):
    model = Parcel
    template_name = 'land_management/parcel_form.html'
    fields = '__all__'
    success_url = reverse_lazy('land_management:parcel_list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Parcel berhasil dibuat!')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Terjadi error. Silakan periksa form Anda.')
        return super().form_invalid(form)

class ParcelUpdateView(UpdateView):
    model = Parcel
    template_name = 'land_management/parcel_form.html'
    fields = '__all__'
    success_url = reverse_lazy('land_management:parcel_list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Parcel berhasil diupdate!')
        return super().form_valid(form)

class ParcelDeleteView(DeleteView):
    model = Parcel
    template_name = 'land_management/parcel_confirm_delete.html'
    success_url = reverse_lazy('land_management:parcel_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Parcel berhasil dihapus!')
        return super().delete(request, *args, **kwargs)

class ClaimListView(ListView):
    model = Claim
    template_name = 'land_management/claim_list.html'
    context_object_name = 'claims'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = super().get_queryset().select_related('id_parcel')
        
        # Filter by status
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
            
        # Filter by jenis claim
        jenis = self.request.GET.get('jenis')
        if jenis:
            queryset = queryset.filter(jenis_claim=jenis)
            
        # Filter by date range
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        if start_date:
            queryset = queryset.filter(tanggal_mulai__gte=start_date)
        if end_date:
            queryset = queryset.filter(tanggal_mulai__lte=end_date)
            
        return queryset.order_by('-tanggal_mulai')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        queryset = self.get_queryset()
        
        context.update({
            'total_claims': Claim.objects.count(),
            'active_claims': Claim.objects.filter(status='Proses').count(),
            'completed_claims': Claim.objects.filter(status='Selesai').count(),
            'rejected_claims': Claim.objects.filter(status='Ditolak').count(),
        })
        return context

class ClaimDetailView(DetailView):
    model = Claim
    template_name = 'land_management/claim_detail.html'
    context_object_name = 'claim'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['riwayat'] = ClaimRiwayat.objects.filter(id_claim=self.object).order_by('-tanggal')
        context['mediasi'] = self.object.mediasi_set.all()
        context['pidana'] = self.object.pidana_set.all()
        context['perdata'] = self.object.perdata_set.all()
        return context

class ClaimCreateView(CreateView):
    model = Claim
    template_name = 'land_management/claim_form.html'
    fields = '__all__'
    success_url = reverse_lazy('land_management:claim_list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Claim berhasil dibuat!')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Terjadi error. Silakan periksa form Anda.')
        return super().form_invalid(form)

class ClaimUpdateView(UpdateView):
    model = Claim
    template_name = 'land_management/claim_form.html'
    fields = '__all__'
    success_url = reverse_lazy('land_management:claim_list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Claim berhasil diupdate!')
        return super().form_valid(form)

class ClaimDeleteView(DeleteView):
    model = Claim
    template_name = 'land_management/claim_confirm_delete.html'
    success_url = reverse_lazy('land_management:claim_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Claim berhasil dihapus!')
        return super().delete(request, *args, **kwargs)
    
class StakeholderListView(ListView):
    model = Stakeholder
    template_name = 'land_management/stakeholder_list.html'
    context_object_name = 'stakeholders'
    paginate_by = 20

class StakeholderDetailView(DetailView):
    model = Stakeholder
    template_name = 'land_management/stakeholder_detail.html'
    context_object_name = 'stakeholder'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['involvements'] = StakeholderInvolvement.objects.filter(sh_id=self.object)
        context['komplains'] = Komplain.objects.filter(id_pelapor_stakeholder=self.object)
        return context

# Similar CRUD views for other models...
# You can generate them following the same pattern

def search_view(request):
    query = request.GET.get('q', '')
    results = {}
    
    if query:
        results['parcels'] = Parcel.objects.filter(
            Q(nama_parcel__icontains=query) |
            Q(desa__icontains=query) |
            Q(pemegang_hak__icontains=query)
        )
        results['claims'] = Claim.objects.filter(
            Q(jenis_claim__icontains=query) |
            Q(uraian__icontains=query)
        )
        results['stakeholders'] = Stakeholder.objects.filter(
            Q(nama__icontains=query) |
            Q(alamat__icontains=query)
        )
    
    return render(request, 'land_management/search_results.html', {
        'results': results,
        'query': query
    })
def index(request):
    if request.method == "POST":
        try:
            uploaded_file = request.FILES["shapefile"]

            with tempfile.TemporaryDirectory() as tmpdir:
                zip_path = os.path.join(tmpdir, uploaded_file.name)
                with open(zip_path, "wb+") as f:
                    for chunk in uploaded_file.chunks():
                        f.write(chunk)

                # Ekstrak file ZIP
                with zipfile.ZipFile(zip_path, "r") as zip_ref:
                    zip_ref.extractall(tmpdir)

                shp_files = [f for f in os.listdir(tmpdir) if f.endswith(".shp")]
                if not shp_files:
                    return JsonResponse({"error": "File SHP tidak ditemukan di ZIP."}, status=400)

                shp_path = os.path.join(tmpdir, shp_files[0])
                gdf_input = gpd.read_file(shp_path)

            gdf_input = gdf_input.to_crs("EPSG:32751")

            layers = {
                "APL": gpd.read_file("DATA/APL.shp"),
                "HGB": gpd.read_file("DATA/HGB.shp"),
                "IPPKH": gpd.read_file("DATA/IPPKH.shp"),
                "IUPK": gpd.read_file("DATA/IUPK.shp"),
                "KKPR": gpd.read_file("DATA/KKPR.shp"),
                "Kawasan Hutan": gpd.read_file("DATA/Kawasan Hutan.shp"),
                "Lahan Bebas": gpd.read_file("DATA/Lahan Bebas.shp"),
            }

            results = []
            map_layers = {}

            for name, gdf in layers.items():
                gdf = gdf.to_crs("EPSG:32751")
                clipped = gpd.overlay(gdf, gdf_input, how="intersection")

                if clipped.empty:
                    area_m2 = 0
                else:
                    clipped["area_m2"] = clipped.geometry.area
                    area_m2 = clipped["area_m2"].sum()

                    # Konversi ke GeoJSON
                    map_layers[name] = json.loads(clipped.to_crs(4326).to_json())

                results.append({
                    "Layer": name,
                    "jumlah_fitur": len(clipped),
                    "Total Luas (m²)": round(area_m2, 2),
                    "luas": round(area_m2 / 10_000, 4),
                })

            # GeoJSON polygon input (outline merah)
            input_geojson = json.loads(gdf_input.to_crs(4326).to_json())

            context = {
                "results": results,
                "input_geojson": json.dumps(input_geojson),
                "layers_geojson": json.dumps(map_layers),
            }

            return render(request, "analisis_map.html", context)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return render(request, "analisis_form.html")

