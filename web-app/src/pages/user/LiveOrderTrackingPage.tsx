import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, Bike, CheckCircle2, Clock, MapPin, Phone } from 'lucide-react';
import { LiveMap } from '../../components/tracking/LiveMap';
import { fetchOsrmRoute, type OsrmRouteResult } from '../../components/tracking/osrmRoute';
import { userFeaturesApi } from '../../services/userFeaturesApi';

export const LiveOrderTrackingPage: React.FC = () => {
  const { orderId = '0', type = 'INDIVIDUAL' } = useParams();
  const navigate = useNavigate();

  const [status, setStatus] = useState('PLACED');
  const [coords, setCoords] = useState<{ lat: number; lng: number } | null>(null);
  const [destCoords, setDestCoords] = useState<{ lat: number; lng: number } | null>(null);
  const [driverName, setDriverName] = useState('Assigning partner...');
  const [vehicle, setVehicle] = useState('');
  const [addressLine, setAddressLine] = useState('');
  const [routeInfo, setRouteInfo] = useState<OsrmRouteResult | null>(null);

  useEffect(() => {
    const numericId = Number(orderId);
    if (!numericId) return;

    userFeaturesApi
      .getOrderTracking(numericId, type)
      .then((res) => {
        if (res.currentStatus) setStatus(res.currentStatus);
        if (res.deliveryLocation?.latitude && res.deliveryLocation?.longitude) {
          setCoords({
            lat: Number(res.deliveryLocation.latitude),
            lng: Number(res.deliveryLocation.longitude),
          });
        }
        const addr = res.deliveryAddress as { line1?: string; latitude?: number; longitude?: number } | undefined;
        if (addr?.line1) setAddressLine(addr.line1);
        if (addr?.latitude && addr?.longitude) {
          setDestCoords({ lat: Number(addr.latitude), lng: Number(addr.longitude) });
        }
        if (res.deliveryPerson?.name) setDriverName(res.deliveryPerson.name);
        if (res.deliveryPerson?.vehicle) setVehicle(res.deliveryPerson.vehicle);
      })
      .catch(() => {});

    const interval = window.setInterval(() => {
      userFeaturesApi
        .getLiveLocation(numericId)
        .then((res) => {
          if (res.location?.latitude && res.location?.longitude) {
            setCoords({
              lat: Number(res.location.latitude),
              lng: Number(res.location.longitude),
            });
          }
        })
        .catch(() => {});
    }, 8000);

    return () => window.clearInterval(interval);
  }, [orderId, type]);

  useEffect(() => {
    if (!coords || !destCoords) return;
    let cancelled = false;
    void fetchOsrmRoute(coords.lat, coords.lng, destCoords.lat, destCoords.lng).then((res) => {
      if (!cancelled && res) setRouteInfo(res);
    });
    return () => {
      cancelled = true;
    };
  }, [coords, destCoords]);

  const timeline = [
    { label: 'Order Placed', done: true },
    { label: 'Kitchen Preparing', done: ['PREPARING', 'CONFIRMED', 'OUT_FOR_DELIVERY', 'DELIVERED', 'COMPLETED'].includes(status) },
    { label: 'Out for Delivery', done: ['OUT_FOR_DELIVERY', 'DELIVERED', 'COMPLETED'].includes(status), active: status === 'OUT_FOR_DELIVERY' },
    { label: 'Delivered', done: ['DELIVERED', 'COMPLETED'].includes(status) },
  ];

  return (
    <div className="max-w-3xl mx-auto space-y-5">
      <div className="flex items-center gap-3">
        <button type="button" onClick={() => navigate(-1)} className="p-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 cursor-pointer">
          <ArrowLeft className="w-4 h-4" />
        </button>
        <div>
          <h1 className="text-xl font-bold text-ink-primary">Live Tracking #{orderId}</h1>
          <p className="text-xs text-ink-secondary">Status: {status.replace(/_/g, ' ')} • {type}</p>
        </div>
      </div>

      <div className="bg-surface-card rounded-3xl border border-gray-200 overflow-hidden">
        {coords ? (
          <div className="relative">
            <LiveMap
              driverLat={coords.lat}
              driverLng={coords.lng}
              destLat={destCoords?.lat}
              destLng={destCoords?.lng}
              routePoints={routeInfo?.points}
              driverLabel={driverName}
              destLabel={addressLine || 'Delivery Address'}
              className="h-72 w-full z-0"
            />
            <span className="absolute bottom-3 left-3 z-[400] px-3 py-1 rounded-xl bg-white/95 text-xs font-semibold text-ink-primary shadow-sm">
              {routeInfo ? `ETA ~${routeInfo.durationMin} min • ${routeInfo.distanceKm} km` : `GPS: ${coords.lat.toFixed(4)}, ${coords.lng.toFixed(4)}`}
            </span>
          </div>
        ) : (
          <div className="h-64 bg-linear-to-br from-teal-50 via-emerald-50 to-sky-50 relative flex flex-col items-center justify-center p-6 text-center">
            <div className="w-12 h-12 rounded-full bg-accent-teal text-white flex items-center justify-center shadow-md mb-3 animate-bounce">
              <Bike className="w-6 h-6" />
            </div>
            <p className="text-sm font-bold text-ink-primary">Waiting for Live GPS Signal</p>
            {addressLine && (
              <span className="mt-3 inline-flex items-center gap-1 px-3 py-1 rounded-full bg-white text-xs font-semibold text-accent-teal shadow-xs">
                <MapPin className="w-3.5 h-3.5" />
                {addressLine}
              </span>
            )}
          </div>
        )}

        <div className="p-5 border-t border-gray-100 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-2xl bg-teal-50 text-accent-teal flex items-center justify-center font-bold">
              {driverName.charAt(0)}
            </div>
            <div>
              <p className="text-sm font-bold text-ink-primary">{driverName}</p>
              {vehicle && <p className="text-xs text-ink-muted">{vehicle}</p>}
            </div>
          </div>
          <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-accent-teal">
            <Phone className="w-3.5 h-3.5" />
            <span>{status.replace(/_/g, ' ')}</span>
          </span>
        </div>
      </div>

      <div className="bg-surface-card rounded-3xl border border-gray-200 p-6 space-y-4">
        <h2 className="text-base font-bold text-ink-primary">Delivery Timeline</h2>
        <div className="space-y-4">
          {timeline.map((s) => (
            <div key={s.label} className="flex items-center gap-3">
              {s.done ? (
                <CheckCircle2 className={`w-5 h-5 shrink-0 ${s.active ? 'text-brand-orange' : 'text-admin-green-dark'}`} />
              ) : (
                <Clock className="w-5 h-5 text-gray-300 shrink-0" />
              )}
              <span className={`text-sm ${s.done ? 'font-semibold text-ink-primary' : 'text-ink-muted'}`}>{s.label}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
