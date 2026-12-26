import { httpClient } from './httpClient';
import type { AuthUser, UserRole } from '../types';

export interface LoginResponseDto {
  success: boolean;
  message: string;
  data?: {
    user: AuthUser;
    access_token: string;
    refresh_token: string;
  };
}

export interface SimpleResponseDto {
  success: boolean;
  message: string;
}

export const authApi = {
  login(email: string, password: string, role: UserRole) {
    return httpClient.postJson<LoginResponseDto>(
      'login.php',
      { email, password, role },
      { skipAuth: true }
    );
  },

  register(name: string, email: string, password: string, confirmPassword: string, role: UserRole) {
    return httpClient.postJson<SimpleResponseDto>(
      'register.php',
      { name, email, password, confirmPassword, role },
      { skipAuth: true }
    );
  },

  sendOtp(email: string) {
    return httpClient.postJson<SimpleResponseDto>(
      'api/forgot_password.php',
      { email },
      { skipAuth: true }
    );
  },

  verifyOtp(email: string, otp: string) {
    return httpClient.postJson<SimpleResponseDto>(
      'api/verify_otp.php',
      { email, otp },
      { skipAuth: true }
    );
  },

  resetPassword(email: string, password: string, confirmPassword: string = password) {
    return httpClient.postJson<SimpleResponseDto>(
      'api/reset_password.php',
      { email, password, confirm_password: confirmPassword },
      { skipAuth: true }
    );
  },

  verifyUserHome(userId: number) {
    return httpClient.get<{ status?: string; data?: { userStats?: { userId?: number; role?: UserRole } } }>(
      `get_user_home.php?user_id=${userId}`
    );
  },

  userLogout(userId: number) {
    return httpClient.postJson<Record<string, unknown>>('user_logout.php', { user_id: userId });
  },

  adminLogout() {
    return httpClient.postJson<Record<string, unknown>>('admin_logout.php', {});
  },
};
