export interface OsrmRouteResult {
  points: [number, number][];
  distanceKm: number;
  durationMin: number;
  steps: { instruction: string; distanceM: number }[];
  isFallback?: boolean;
}

function haversineKm(lat1: number, lon1: number, lat2: number, lon2: number): number {
  const toRad = (deg: number) => (deg * Math.PI) / 180;
  const R = 6371;
  const dLat = toRad(lat2 - lat1);
  const dLon = toRad(lon2 - lon1);
  const a =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}

export function estimateFallbackRoute(
  startLat: number,
  startLng: number,
  endLat: number,
  endLng: number
): OsrmRouteResult {
  const km = Number(haversineKm(startLat, startLng, endLat, endLng).toFixed(1));
  const durationMin = Math.max(1, Math.round((km / 30) * 60));
  return {
    points: [
      [startLat, startLng],
      [endLat, endLng],
    ],
    distanceKm: km,
    durationMin,
    steps: [],
    isFallback: true,
  };
}

export async function fetchOsrmRoute(
  startLat: number,
  startLng: number,
  endLat: number,
  endLng: number
): Promise<OsrmRouteResult> {
  try {
    const url = `https://router.project-osrm.org/route/v1/driving/${startLng},${startLat};${endLng},${endLat}?overview=full&geometries=geojson&steps=true`;
    const res = await fetch(url);
    if (!res.ok) return estimateFallbackRoute(startLat, startLng, endLat, endLng);
    const data = (await res.json()) as {
      routes?: {
        distance?: number;
        duration?: number;
        geometry?: { coordinates?: [number, number][] };
        legs?: {
          steps?: {
            name?: string;
            distance?: number;
            maneuver?: { type?: string; modifier?: string };
          }[];
        }[];
      }[];
    };
    const route = data.routes?.[0];
    const coords = route?.geometry?.coordinates;
    if (!coords || coords.length < 2) {
      return estimateFallbackRoute(startLat, startLng, endLat, endLng);
    }

    const rawSteps = route?.legs?.[0]?.steps ?? [];
    const steps = rawSteps
      .filter((s) => (s.distance ?? 0) > 15 || s.maneuver?.type === 'arrive')
      .slice(0, 6)
      .map((s) => {
        const action = [s.maneuver?.type, s.maneuver?.modifier].filter(Boolean).join(' ').replace(/_/g, ' ');
        const road = s.name ? ` onto ${s.name}` : '';
        return {
          instruction: `${action || 'Continue'}${road}`.trim(),
          distanceM: Math.round(s.distance ?? 0),
        };
      });

    return {
      points: coords.map(([lng, lat]) => [lat, lng]),
      distanceKm: Number(((route?.distance ?? 0) / 1000).toFixed(1)),
      durationMin: Math.max(1, Math.round((route?.duration ?? 0) / 60)),
      steps,
    };
  } catch {
    return estimateFallbackRoute(startLat, startLng, endLat, endLng);
  }
}
