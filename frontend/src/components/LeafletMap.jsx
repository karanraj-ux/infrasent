import React, { useEffect, useState } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Circle, useMapEvents } from 'react-leaflet';
import L from 'leaflet';
import { SeverityBadge } from './SeverityBadge';
import { StatusBadge } from './StatusBadge';
import { MapPin, Navigation, Eye, AlertTriangle } from 'lucide-react';

// Fix default Leaflet icon paths
try {
  delete L.Icon.Default.prototype._getIconUrl;
  L.Icon.Default.mergeOptions({
    iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
    iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
    shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
  });
} catch (e) {
  console.warn("Leaflet default icon setup warning:", e);
}

// Custom colored pin generator for severity
const createSeverityPin = (severity, isSelected = false) => {
  const colors = {
    Critical: '#f43f5e',
    High: '#f97316',
    Medium: '#eab308',
    Low: '#10b981',
  };
  const color = colors[severity] || '#3b82f6';
  const size = isSelected ? 36 : 28;

  const svgHtml = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="${size}" height="${size}">
      <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
        <feDropShadow dx="0" dy="2" stdDeviation="2" flood-color="#000" flood-opacity="0.4"/>
      </filter>
      <path fill="${color}" filter="url(#shadow)" stroke="#ffffff" stroke-width="2" d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7z"/>
      <circle cx="12" cy="9" r="3.2" fill="#ffffff" />
    </svg>
  `;

  return L.divIcon({
    html: svgHtml,
    className: 'custom-leaflet-pin',
    iconSize: [size, size],
    iconAnchor: [size / 2, size],
    popupAnchor: [0, -size],
  });
};

// Custom user live location pin
const createUserPin = () => {
  return L.divIcon({
    html: `
      <div style="position:relative; width:24px; height:24px; display:flex; align-items:center; justify-content:center;">
        <div style="position:absolute; width:24px; height:24px; border-radius:50%; background:#3b82f6; opacity:0.4; animation:ping 1.5s cubic-bezier(0,0,0.2,1) infinite;"></div>
        <div style="position:absolute; width:14px; height:14px; border-radius:50%; background:#1d4ed8; border:2.5px solid #ffffff; box-shadow:0 2px 8px rgba(0,0,0,0.4);"></div>
      </div>
    `,
    className: 'user-live-pin',
    iconSize: [24, 24],
    iconAnchor: [12, 12],
    popupAnchor: [0, -12]
  });
};

// Map click listener for interactive location picking
const LocationPicker = ({ onLocationSelect, activeLocation }) => {
  useMapEvents({
    click(e) {
      if (onLocationSelect) {
        onLocationSelect(e.latlng.lat, e.latlng.lng);
      }
    },
  });

  if (!activeLocation) return null;

  return (
    <Marker
      position={[activeLocation.lat, activeLocation.lng]}
      icon={createSeverityPin('Critical', true)}
    >
      <Popup>
        <div className="text-xs font-semibold p-1">
          📍 Selected Civic Issue Location<br/>
          <span className="text-slate-500 font-normal">
            {activeLocation.lat.toFixed(4)}, {activeLocation.lng.toFixed(4)}
          </span>
        </div>
      </Popup>
    </Marker>
  );
};

export const LeafletMap = ({
  complaints = [],
  center = [12.9716, 77.5946],
  zoom = 12,
  height = '480px',
  onSelectComplaint,
  isPickerMode = false,
  pickerLocation,
  onLocationSelect,
  showHeatCircles = true,
  userLocation = null,
  radiusKm = null
}) => {
  const validComp = complaints.find(c => c && c.latitude && c.longitude);
  const mapCenter = pickerLocation 
    ? [pickerLocation.lat, pickerLocation.lng] 
    : (userLocation 
        ? [userLocation.lat, userLocation.lng] 
        : (validComp ? [validComp.latitude, validComp.longitude] : center));

  return (
    <div style={{ height }} className="relative w-full rounded-2xl overflow-hidden shadow-lg border border-slate-200 dark:border-slate-800">
      <MapContainer
        center={mapCenter}
        zoom={zoom}
        scrollWheelZoom={true}
        key={`${mapCenter[0]}-${mapCenter[1]}-${userLocation ? userLocation.lat : 'default'}`}
        className="w-full h-full"
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        {/* User Live GPS Marker & Proximity Circle */}
        {userLocation && (
          <React.Fragment>
            <Marker
              position={[userLocation.lat, userLocation.lng]}
              icon={createUserPin()}
            >
              <Popup>
                <div className="text-xs font-bold p-1 text-slate-900">
                  📍 Your Location: {userLocation.name || 'Current GPS'}<br />
                  <span className="text-[11px] font-normal text-slate-500">
                    Showing nearby civic issues within {radiusKm ? `${radiusKm} km` : 'neighborhood'}
                  </span>
                </div>
              </Popup>
            </Marker>
            {radiusKm && (
              <Circle
                center={[userLocation.lat, userLocation.lng]}
                radius={radiusKm * 1000}
                pathOptions={{
                  color: '#2563eb',
                  fillColor: '#60a5fa',
                  fillOpacity: 0.08,
                  weight: 1.5,
                  dashArray: '5, 5'
                }}
              />
            )}
          </React.Fragment>
        )}

        {/* Picker Mode */}
        {isPickerMode && (
          <LocationPicker
            onLocationSelect={onLocationSelect}
            activeLocation={pickerLocation}
          />
        )}

        {/* Existing Complaints Markers */}
        {!isPickerMode && complaints.map((comp) => {
          if (!comp.latitude || !comp.longitude) return null;
          const isDup = Boolean(comp.duplicate_of_id);

          return (
            <React.Fragment key={comp.id}>
              {/* Heat radius / Duplicate indicator circle */}
              {showHeatCircles && (
                <Circle
                  center={[comp.latitude, comp.longitude]}
                  radius={isDup ? 180 : (comp.severity === 'Critical' ? 320 : 180)}
                  pathOptions={{
                    color: isDup ? '#a855f7' : (comp.severity === 'Critical' ? '#f43f5e' : '#3b82f6'),
                    fillColor: isDup ? '#c084fc' : (comp.severity === 'Critical' ? '#fb7185' : '#60a5fa'),
                    fillOpacity: isDup ? 0.25 : 0.15,
                    weight: isDup ? 2 : 1,
                    dashArray: isDup ? '4, 4' : null
                  }}
                />
              )}

              <Marker
                position={[comp.latitude, comp.longitude]}
                icon={createSeverityPin(comp.severity)}
              >
                <Popup>
                  <div className="p-1 min-w-[220px] max-w-[260px] text-slate-900">
                    <div className="flex items-center justify-between mb-1.5">
                      <span className="text-[10px] font-mono text-slate-500 font-bold">
                        {comp.complaint_number}
                      </span>
                      <StatusBadge status={comp.status} />
                    </div>

                    <h4 className="text-xs font-bold line-clamp-1 mb-1 text-slate-900">
                      {comp.title}
                    </h4>

                    <p className="text-[11px] text-slate-600 line-clamp-2 mb-2">
                      {comp.description}
                    </p>

                    <div className="flex items-center justify-between pt-1.5 border-t border-slate-100">
                      <SeverityBadge severity={comp.severity} />
                      {onSelectComplaint && (
                        <button
                          onClick={() => onSelectComplaint(comp)}
                          className="px-2 py-1 rounded bg-brand-600 text-white text-[11px] font-medium hover:bg-brand-700 flex items-center space-x-1"
                        >
                          <Eye className="w-3 h-3" />
                          <span>View Details</span>
                        </button>
                      )}
                    </div>

                    {isDup && (
                      <div className="mt-1.5 flex items-center space-x-1 text-[10px] text-purple-700 bg-purple-50 px-1.5 py-0.5 rounded">
                        <AlertTriangle className="w-2.5 h-2.5 flex-shrink-0" />
                        <span>AI Linked Duplicate Cluster</span>
                      </div>
                    )}
                  </div>
                </Popup>
              </Marker>
            </React.Fragment>
          );
        })}
      </MapContainer>

      {/* Floating Map Legend */}
      <div className="absolute bottom-3 left-3 z-[1000] bg-white/90 dark:bg-slate-900/90 backdrop-blur-md px-3 py-2 rounded-xl shadow-lg border border-slate-200 dark:border-slate-800 text-[11px]">
        <div className="font-semibold text-slate-700 dark:text-slate-300 mb-1">Severity Legend</div>
        <div className="grid grid-cols-2 gap-x-3 gap-y-1">
          <div className="flex items-center space-x-1.5">
            <span className="w-2 h-2 rounded-full bg-rose-500" />
            <span className="text-slate-600 dark:text-slate-400">Critical</span>
          </div>
          <div className="flex items-center space-x-1.5">
            <span className="w-2 h-2 rounded-full bg-orange-500" />
            <span className="text-slate-600 dark:text-slate-400">High</span>
          </div>
          <div className="flex items-center space-x-1.5">
            <span className="w-2 h-2 rounded-full bg-yellow-500" />
            <span className="text-slate-600 dark:text-slate-400">Medium</span>
          </div>
          <div className="flex items-center space-x-1.5">
            <span className="w-2 h-2 rounded-full bg-purple-500" />
            <span className="text-slate-600 dark:text-slate-400">Duplicate</span>
          </div>
        </div>
      </div>
    </div>
  );
};
