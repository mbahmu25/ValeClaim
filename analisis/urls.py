from django.urls import path
from . import views
from django.urls import path


app_name = 'analisis'

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('analisis/', views.index, name='analisis_index'),
    # Parcel URLs   
    path('parcels/', views.ParcelListView.as_view(), name='parcel_list'),
    path('parcels/<int:pk>/', views.ParcelDetailView.as_view(), name='parcel_detail'),
    path('parcels/create/', views.ParcelCreateView.as_view(), name='parcel_create'),
    path('parcels/<int:pk>/update/', views.ParcelUpdateView.as_view(), name='parcel_update'),
    path('parcels/<int:pk>/delete/', views.ParcelDeleteView.as_view(), name='parcel_delete'),
    
    # Claim URLs
    path('claims/', views.ClaimListView.as_view(), name='claim_list'),
    path('claims/<int:pk>/', views.ClaimDetailView.as_view(), name='claim_detail'),
    path('claims/create/', views.ClaimCreateView.as_view(), name='claim_create'),
    path('claims/<int:pk>/update/', views.ClaimUpdateView.as_view(), name='claim_update'),
    path('claims/<int:pk>/delete/', views.ClaimDeleteView.as_view(), name='claim_delete'),
    
    # Stakeholder URLs
    path('stakeholders/', views.StakeholderListView.as_view(), name='stakeholder_list'),
    path('stakeholders/<int:pk>/', views.StakeholderDetailView.as_view(), name='stakeholder_detail'),
    
    # Search
    path('search/', views.search_view, name='search'),
]