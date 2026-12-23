import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { ShieldCheck } from 'lucide-react';
import { authApi } from '../../services/authApi';
import { AuthLayout } from './AuthLayout';

export const VerifyOtpPage: React.FC = () => {
  const { email = '' } = useParams();
  const decodedEmail = decodeURIComponent(email);
  const maskedEmail = decodedEmail.replace(/(?<=.).(?=.*@)/g, '*');
  const navigate = useNavigate();

  const [otp, setOtp] = useState('');
  const [seconds, setSeconds] = useState(60);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (seconds <= 0) return;
    const id = window.setInterval(() => setSeconds((s) => s - 1), 1000);
    return () => window.clearInterval(id);
  }, [seconds]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (otp.trim().length < 4) {
      setError('Please enter the verification code.');
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const resp = await authApi.verifyOtp(decodedEmail, otp.trim());
      if (!resp.success) throw new Error(resp.message || 'Invalid OTP');
      navigate(`/reset-password/${encodeURIComponent(decodedEmail)}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'OTP verification failed');
    } finally {
      setLoading(false);
    }
  };

  const handleResend = async () => {
    setError(null);
    try {
      await authApi.sendOtp(decodedEmail);
      setSeconds(60);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to resend OTP');
    }
  };

  return (
    <AuthLayout
      title="Verify OTP"
      subtitle={`Enter the verification code sent to ${maskedEmail || 'your email'}.`}
      showBack
    >
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && (
          <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs font-medium text-red-700">
            {error}
          </div>
        )}

        <div>
          <label htmlFor="otp-input" className="block text-xs font-semibold text-ink-secondary mb-1.5">
            Verification Code
          </label>
          <div className="relative">
            <ShieldCheck className="w-4 h-4 text-ink-muted absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              id="otp-input"
              type="text"
              inputMode="numeric"
              maxLength={6}
              value={otp}
              onChange={(e) => setOtp(e.target.value.replace(/\D/g, ''))}
              placeholder="Enter 6-digit OTP"
              className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-gray-200 text-sm tracking-widest font-semibold focus:outline-none focus:ring-2 focus:ring-brand-orange/30 focus:border-brand-orange"
            />
          </div>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full py-3 rounded-xl bg-brand-orange hover:bg-brand-orange-dark text-white font-semibold text-sm transition-colors cursor-pointer disabled:opacity-60"
        >
          {loading ? 'Verifying...' : 'Verify & Continue'}
        </button>

        <div className="text-center text-xs text-ink-secondary">
          {seconds > 0 ? (
            <span>Resend code in {seconds}s</span>
          ) : (
            <button
              type="button"
              onClick={handleResend}
              className="font-semibold text-brand-orange hover:underline cursor-pointer"
            >
              Resend OTP
            </button>
          )}
        </div>
      </form>
    </AuthLayout>
  );
};
