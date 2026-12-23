import React, { useEffect, useRef } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

interface LiveMapProps {
  driverLat: number;
  driverLng: number;
  destLat?: number | null;
  destLng?: number | null;
  routePoints?: [number, number][] | null;
  driverLabel?: string;
  destLabel?: string;
  className?: string;
}

const createPinIcon = (bgColor: string, label: string) =>
  L.divIcon({
    className: '',
    html: `<div style="display:flex;align-items:center;justify-content:center;width:32px;height:32px;border-radius:9999px;background:${bgColor};color:#fff;font-weight:700;font-size:12px;border:2px solid #fff;box-shadow:0 2px 8px rgba(0,0,0,0.3);">${label}</div>`,
    iconSize: [32, 32],
    iconAnchor: [16, 16],
  });

export const LiveMap: React.FC<LiveMapProps> = ({
  driverLat,
  driverLng,
  destLat,
  destLng,
  routePoints,
  driverLabel = 'Delivery Partner',
  destLabel = 'Drop-off Location',
  className = 'h-72 w-full',
}) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);
  const driverMarkerRef = useRef<L.Marker | null>(null);
  const destMarkerRef = useRef<L.Marker | null>(null);
  const routeLineRef = useRef<L.Polyline | null>(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = L.map(containerRef.current, {
      center: [driverLat, driverLng],
      zoom: 15,
      zoomControl: true,
    });

    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}', {
      attribution: 'Tiles &copy; Esri &mdash; Esri, HERE, Garmin, OpenStreetMap contributors',
      maxZoom: 19,
    }).addTo(map);

    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
      driverMarkerRef.current = null;
      destMarkerRef.current = null;
      routeLineRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    if (!driverMarkerRef.current) {
      driverMarkerRef.current = L.marker([driverLat, driverLng], {
        icon: createPinIcon('#00897b', 'D'),
      })
        .bindPopup(driverLabel)
        .addTo(map);
    } else {
      driverMarkerRef.current.setLatLng([driverLat, driverLng]);
    }

    if (destLat != null && destLng != null) {
      if (!destMarkerRef.current) {
        destMarkerRef.current = L.marker([destLat, destLng], {
          icon: createPinIcon('#ff6b00', 'U'),
        })
          .bindPopup(destLabel)
          .addTo(map);
      } else {
        destMarkerRef.current.setLatLng([destLat, destLng]);
      }

      const hasRoadRoute = Boolean(routePoints && routePoints.length > 2);
      const lineCoords: [number, number][] = hasRoadRoute
        ? (routePoints as [number, number][])
        : [
            [driverLat, driverLng],
            [destLat, destLng],
          ];

      if (!routeLineRef.current) {
        routeLineRef.current = L.polyline(lineCoords, {
          color: '#00897b',
          weight: hasRoadRoute ? 5 : 4,
          opacity: 0.85,
          dashArray: hasRoadRoute ? undefined : '6 6',
        }).addTo(map);
      } else {
        routeLineRef.current.setLatLngs(lineCoords);
        routeLineRef.current.setStyle({
          weight: hasRoadRoute ? 5 : 4,
          dashArray: hasRoadRoute ? undefined : '6 6',
        });
      }

      map.fitBounds(L.latLngBounds(lineCoords), { padding: [40, 40], maxZoom: 16 });
    } else {
      map.setView([driverLat, driverLng], map.getZoom(), { animate: true });
    }
  }, [driverLat, driverLng, destLat, destLng, routePoints, driverLabel, destLabel]);

  return <div ref={containerRef} className={className} />;
};
