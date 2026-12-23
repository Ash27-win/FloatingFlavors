import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, CheckCircle2, Clock, MapPin, Navigation, Route } from 'lucide-react';
import { LiveMap } from '../../components/tracking/LiveMap';
import { fetchOsrmRoute, type OsrmRouteResult } from '../../components/tracking/osrmRoute';
import { useSession } from '../../context/SessionContext';
import { deliveryApi } from '../../services/deliveryApi';

export const DeliveryTrackingPage: React.FC = () => {
  const { orderId = '0' } = useParams();
  const navigate = useNavigate();
  const { user } = useSession();

  const [arrived, setArrived] = useState(false);
  const [coords, setCoords] = useState<{ lat: number; lng: number }>({ lat: 12.9784, lng: 77.6408 });
  const [destCoords, setDestCoords] = useState<{ lat: number; lng: number } | null>(null);
  const [destAddress, setDestAddress] = useState('');
  const [routeInfo, setRouteInfo] = useState<OsrmRouteResult | null>(null);

  useEffect(() => {
    const numericId = Number(orderId);
    const partnerId = user?.id ?? 0;
    if (!numericId || !partnerId) return;

    deliveryApi
      .getTrackingDetails(numericId)
      .then((res) => {
        const addr =
          res.deliveryAddress ??
          (res.data as { deliveryAddress?: { line1?: string; city?: string; latitude?: number; longitude?: number } } | undefined)
            ?.deliveryAddress;
        if (addr?.line1) {
          setDestAddress([addr.line1, addr.city].filter(Boolean).join(', '));
        }
        if (addr?.latitude && addr?.longitude) {
          setDestCoords({ lat: Number(addr.latitude), lng: Number(addr.longitude) });
        } else {
          const d = res.data as { customer_lat?: number; customer_lng?: number; driver_lat?: number; driver_lng?: number } | undefined;
          if (d?.customer_lat && d?.customer_lng) {
            setDestCoords({ lat: Number(d.customer_lat), lng: Number(d.customer_lng) });
          }
          if (d?.driver_lat && d?.driver_lng) {
            setCoords({ lat: Number(d.driver_lat), lng: Number(d.driver_lng) });
          }
        }
      })
      .catch(() => {});

    const interval = window.setInterval(() => {
      if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
          (pos) => {
            const { latitude, longitude } = pos.coords;
            setCoords({ lat: latitude, lng: longitude });
            void deliveryApi.updateLiveLocation(numericId, latitude, longitude, partnerId).catch(() => {});
          },
          () => {
            void deliveryApi.updateLiveLocation(numericId, coords.lat, coords.lng, partnerId).catch(() => {});
          }
        );
      }
    }, 10000);

    return () => window.clearInterval(interval);
  }, [orderId, user?.id, coords.lat, coords.lng]);

  useEffect(() => {
    if (!destCoords) return;
    let cancelled = false;
    void fetchOsrmRoute(coords.lat, coords.lng, destCoords.lat, destCoords.lng).then((res) => {
      if (!cancelled && res) setRouteInfo(res);
    });
    return () => {
      cancelled = true;
    };
  }, [coords.lat, coords.lng, destCoords]);

  const handleMarkArrived = async () => {
    await deliveryApi.markArrived(Number(orderId)).catch(() => {});
    setArrived(true);
  };

  return (
    <div className="max-w-3xl mx-auto space-y-5">
      <div className="flex items-center gap-3">
        <button type="button" onClick={() => navigate(-1)} className="p-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 cursor-pointer">
          <ArrowLeft className="w-4 h-4" />
        </button>
        <div>
          <h1 className="text-xl font-bold text-ink-primary">Live Navigation • Order #{orderId}</h1>
          <p className="text-xs text-ink-secondary">Interactive Live GPS Map</p>
        </div>
      </div>

      <div className="rounded-2xl bg-accent-teal text-white p-4 flex items-center gap-3 shadow-sm">
        <Navigation className="w-6 h-6 shrink-0" />
        <div>
          <p className="text-sm font-bold">Live GPS Broadcasting Active</p>
          <p className="text-xs text-white/85">
            Coordinates: {coords.lat.toFixed(4)}, {coords.lng.toFixed(4)}
          </p>
        </div>
      </div>

      <div className="bg-surface-card rounded-3xl border border-gray-200 overflow-hidden">
        <LiveMap
          driverLat={coords.lat}
          driverLng={coords.lng}
          destLat={destCoords?.lat}
          destLng={destCoords?.lng}
          routePoints={routeInfo?.points}
          driverLabel="Your Current Location"
          destLabel={destAddress || 'Customer Drop-off'}
          className="h-72 w-full z-0"
        />

        {routeInfo && (
          <div className="px-5 py-3.5 bg-teal-50/70 border-t border-teal-100 flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-4 text-xs font-semibold text-ink-primary">
              <span className="inline-flex items-center gap-1.5 text-accent-teal">
                <Clock className="w-4 h-4" />
                <span>ETA: ~{routeInfo.durationMin} min</span>
              </span>
              <span className="inline-flex items-center gap-1.5">
                <Route className="w-4 h-4 text-accent-teal" />
                <span>{routeInfo.distanceKm} km</span>
              </span>
            </div>
            {destAddress && (
              <span className="inline-flex items-center gap-1 text-xs text-ink-secondary truncate max-w-xs">
                <MapPin className="w-3.5 h-3.5 text-accent-teal shrink-0" />
                <span className="truncate">{destAddress}</span>
              </span>
            )}
          </div>
        )}

        {routeInfo && routeInfo.steps.length > 0 && (
          <div className="px-5 py-3 border-t border-gray-100 bg-gray-50/70 space-y-1.5">
            <p className="text-[11px] font-bold uppercase tracking-wider text-ink-muted">Route Directions</p>
            <div className="grid sm:grid-cols-2 gap-1.5">
              {routeInfo.steps.map((s, idx) => (
                <div key={`${s.instruction}-${idx}`} className="text-xs text-ink-secondary flex items-center justify-between gap-2 bg-white px-2.5 py-1.5 rounded-lg border border-gray-100">
                  <span className="truncate capitalize">{s.instruction}</span>
                  <span className="text-[11px] font-semibold text-accent-teal shrink-0">
                    {s.distanceM >= 1000 ? `${(s.distanceM / 1000).toFixed(1)} km` : `${s.distanceM} m`}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="p-5 border-t border-gray-100 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <p className="text-sm font-bold text-ink-primary">{arrived ? 'Marked as Arrived' : 'En Route to Customer'}</p>
            <p className="text-xs text-ink-muted">Order #{orderId}</p>
          </div>
          <button
            type="button"
            onClick={() => void handleMarkArrived()}
            disabled={arrived}
            className={`px-5 py-2.5 rounded-xl text-xs font-semibold inline-flex items-center justify-center gap-1.5 cursor-pointer ${
              arrived ? 'bg-green-50 text-admin-green-dark cursor-default' : 'bg-admin-green-dark hover:bg-admin-green text-white'
            }`}
          >
            <CheckCircle2 className="w-4 h-4" />
            <span>{arrived ? 'Arrived at Drop-off' : 'Mark Arrived'}</span>
          </button>
        </div>
      </div>
    </div>
  );
};
