import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Building2, CalendarCheck, CheckCircle2, Sparkles, Users } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { userFeaturesApi } from '../../services/userFeaturesApi';
import type { Booking } from '../../types';

export const BookingPage: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useSession();

  const [activeBooking, setActiveBooking] = useState<Booking | null>(null);
  const [loading, setLoading] = useState(true);
  const [bookingType, setBookingType] = useState<'EVENT' | 'COMPANY'>('EVENT');
  const [showForm, setShowForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [eventType, setEventType] = useState('Wedding');
  const [eventName, setEventName] = useState('');
  const [peopleCount, setPeopleCount] = useState('100');
  const [eventDate, setEventDate] = useState('2026-12-30');
  const [eventTime, setEventTime] = useState('19:00');

  const [companyName, setCompanyName] = useState('');
  const [contactPerson, setContactPerson] = useState('');
  const [employeeCount, setEmployeeCount] = useState('50');
  const [contractDuration, setContractDuration] = useState('3 Months');
  const [serviceFrequency, setServiceFrequency] = useState('Daily Lunch');
  const [notes, setNotes] = useState('');

  useEffect(() => {
    if (!user?.id) return;
    setLoading(true);
    userFeaturesApi
      .getUserActiveBooking(user.id)
      .then((res) => {
        if (res.success && res.data) {
          const normalizedId = res.data.id ?? res.data.booking_id ?? 0;
          setActiveBooking({ ...res.data, id: Number(normalizedId) });
        } else {
          setActiveBooking(null);
        }
      })
      .catch(() => setActiveBooking(null))
      .finally(() => setLoading(false));
  }, [user?.id]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user?.id) return;
    setSubmitting(true);
    setError(null);
    try {
      const res = await userFeaturesApi.createBooking({
        user_id: user.id,
        booking_type: bookingType,
        event_type: bookingType === 'EVENT' ? eventType : null,
        event_name: bookingType === 'EVENT' ? eventName : null,
        people_count: bookingType === 'EVENT' ? Number(peopleCount) : null,
        event_date: bookingType === 'EVENT' ? eventDate : null,
        event_time: bookingType === 'EVENT' ? eventTime : null,
        company_name: bookingType === 'COMPANY' ? companyName : null,
        contact_person: bookingType === 'COMPANY' ? contactPerson : null,
        employee_count: bookingType === 'COMPANY' ? Number(employeeCount) : null,
        contract_duration: bookingType === 'COMPANY' ? contractDuration : null,
        service_frequency: bookingType === 'COMPANY' ? serviceFrequency : null,
        notes: notes || null,
      });
      if (!res.success || !res.booking_id) {
        throw new Error(res.message || 'Could not create booking');
      }
      navigate(`/user/booking/${res.booking_id}/menu`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to create booking');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-6 max-w-3xl mx-auto">
      <div>
        <h1 className="text-2xl font-bold text-ink-primary">Catering &amp; Event Bookings</h1>
        <p className="text-sm text-ink-secondary">
          Book custom menus for weddings, celebrations, or recurring corporate meals.
        </p>
      </div>

      {error && (
        <div className="p-3 rounded-2xl bg-red-50 border border-red-200 text-xs font-medium text-red-700">
          {error}
        </div>
      )}

      {loading ? (
        <div className="p-8 text-center text-sm text-ink-muted">Checking active bookings...</div>
      ) : activeBooking && !showForm ? (
        <div className="bg-surface-card rounded-3xl border border-purple-200 p-6 space-y-4 shadow-xs">
          <div className="flex items-start justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="w-11 h-11 rounded-2xl bg-purple-100 text-catering-purple flex items-center justify-center">
                <CalendarCheck className="w-5 h-5" />
              </div>
              <div>
                <span className="text-xs font-semibold uppercase tracking-wider text-catering-purple">
                  Active Booking #{activeBooking.id}
                </span>
                <h2 className="text-lg font-bold text-ink-primary">
                  {activeBooking.event_name ?? activeBooking.company_name}
                </h2>
              </div>
            </div>
            <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-green-50 text-admin-green-dark text-xs font-bold">
              <CheckCircle2 className="w-3.5 h-3.5" />
              {activeBooking.status}
            </span>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs bg-gray-50 p-3.5 rounded-2xl">
            <div>
              <p className="text-ink-muted">Event Type</p>
              <p className="font-semibold text-ink-primary mt-0.5">{activeBooking.event_type ?? activeBooking.booking_type}</p>
            </div>
            <div>
              <p className="text-ink-muted">Guests</p>
              <p className="font-semibold text-ink-primary mt-0.5">{activeBooking.people_count ?? activeBooking.employee_count ?? 0} people</p>
            </div>
            <div>
              <p className="text-ink-muted">Date &amp; Time</p>
              <p className="font-semibold text-ink-primary mt-0.5">
                {activeBooking.event_date ?? 'TBD'} {activeBooking.event_time ? `• ${activeBooking.event_time}` : ''}
              </p>
            </div>
          </div>

          <div className="flex flex-wrap gap-3">
            <button type="button" onClick={() => navigate(`/user/booking/${activeBooking.id}/menu`)} className="px-5 py-2.5 rounded-xl bg-catering-purple hover:bg-purple-700 text-white text-sm font-semibold transition-colors cursor-pointer">
              Customize Event Menu
            </button>
            <button type="button" onClick={() => setShowForm(true)} className="px-5 py-2.5 rounded-xl bg-gray-100 hover:bg-gray-200 text-ink-primary text-sm font-semibold transition-colors cursor-pointer">
              Create New Booking
            </button>
          </div>
        </div>
      ) : (
        <form onSubmit={(e) => void handleSubmit(e)} className="bg-surface-card rounded-3xl border border-gray-200 p-6 space-y-5">
          {activeBooking && (
            <div className="flex justify-end">
              <button type="button" onClick={() => setShowForm(false)} className="text-xs font-semibold text-catering-purple hover:underline cursor-pointer">
                View Active Booking
              </button>
            </div>
          )}

          <div className="grid grid-cols-2 gap-3">
            <button
              type="button"
              onClick={() => setBookingType('EVENT')}
              className={`p-3.5 rounded-2xl border text-left transition-colors cursor-pointer ${
                bookingType === 'EVENT' ? 'border-catering-purple bg-purple-50/70' : 'border-gray-200 hover:bg-gray-50'
              }`}
            >
              <Sparkles className={`w-5 h-5 mb-1.5 ${bookingType === 'EVENT' ? 'text-catering-purple' : 'text-ink-muted'}`} />
              <p className="text-sm font-bold text-ink-primary">Event Booking</p>
              <p className="text-xs text-ink-muted">Weddings, birthdays, parties</p>
            </button>

            <button
              type="button"
              onClick={() => setBookingType('COMPANY')}
              className={`p-3.5 rounded-2xl border text-left transition-colors cursor-pointer ${
                bookingType === 'COMPANY' ? 'border-catering-purple bg-purple-50/70' : 'border-gray-200 hover:bg-gray-50'
              }`}
            >
              <Building2 className={`w-5 h-5 mb-1.5 ${bookingType === 'COMPANY' ? 'text-catering-purple' : 'text-ink-muted'}`} />
              <p className="text-sm font-bold text-ink-primary">Corporate Contract</p>
              <p className="text-xs text-ink-muted">Office meals &amp; recurring catering</p>
            </button>
          </div>

          {bookingType === 'EVENT' ? (
            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-ink-secondary mb-1">Event Type</label>
                <select value={eventType} onChange={(e) => setEventType(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm bg-white">
                  <option>Wedding</option>
                  <option>Birthday Party</option>
                  <option>Anniversary</option>
                  <option>House Warming</option>
                </select>
              </div>
              <div>
                <label className="block text-xs font-semibold text-ink-secondary mb-1">Event Name</label>
                <input type="text" required value={eventName} onChange={(e) => setEventName(e.target.value)} placeholder="e.g. Sharma Reception" className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
              </div>
              <div>
                <label className="block text-xs font-semibold text-ink-secondary mb-1">Guest Count</label>
                <div className="relative">
                  <Users className="w-4 h-4 text-ink-muted absolute left-3 top-1/2 -translate-y-1/2" />
                  <input type="number" min={10} value={peopleCount} onChange={(e) => setPeopleCount(e.target.value)} className="w-full pl-9 pr-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="block text-xs font-semibold text-ink-secondary mb-1">Date</label>
                  <input type="date" value={eventDate} onChange={(e) => setEventDate(e.target.value)} className="w-full px-3 py-2.5 rounded-xl border border-gray-200 text-sm" />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-ink-secondary mb-1">Time</label>
                  <input type="time" value={eventTime} onChange={(e) => setEventTime(e.target.value)} className="w-full px-3 py-2.5 rounded-xl border border-gray-200 text-sm" />
                </div>
              </div>
            </div>
          ) : (
            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-ink-secondary mb-1">Company Name</label>
                <input type="text" required value={companyName} onChange={(e) => setCompanyName(e.target.value)} placeholder="Acme Tech Pvt Ltd" className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
              </div>
              <div>
                <label className="block text-xs font-semibold text-ink-secondary mb-1">Contact Person</label>
                <input type="text" required value={contactPerson} onChange={(e) => setContactPerson(e.target.value)} placeholder="HR / Admin Name" className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
              </div>
              <div>
                <label className="block text-xs font-semibold text-ink-secondary mb-1">Employee Count</label>
                <input type="number" min={10} value={employeeCount} onChange={(e) => setEmployeeCount(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
              </div>
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="block text-xs font-semibold text-ink-secondary mb-1">Duration</label>
                  <select value={contractDuration} onChange={(e) => setContractDuration(e.target.value)} className="w-full px-2.5 py-2.5 rounded-xl border border-gray-200 text-sm bg-white">
                    <option>1 Month</option>
                    <option>3 Months</option>
                    <option>6 Months</option>
                    <option>1 Year</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-ink-secondary mb-1">Frequency</label>
                  <select value={serviceFrequency} onChange={(e) => setServiceFrequency(e.target.value)} className="w-full px-2.5 py-2.5 rounded-xl border border-gray-200 text-sm bg-white">
                    <option>Daily Lunch</option>
                    <option>Weekdays Only</option>
                    <option>Weekly Events</option>
                  </select>
                </div>
              </div>
            </div>
          )}

          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Special Notes</label>
            <textarea rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="Dietary preferences, live counters, serving instructions..." className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>

          <button type="submit" disabled={submitting} className="w-full py-3 rounded-xl bg-catering-purple hover:bg-purple-700 text-white font-semibold text-sm transition-colors cursor-pointer disabled:opacity-60">
            {submitting ? 'Creating Booking...' : 'Continue to Event Menu Selection'}
          </button>
        </form>
      )}
    </div>
  );
};
