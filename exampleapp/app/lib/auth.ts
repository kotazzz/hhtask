import api from './axios';

export interface RegisterData {
  username: string;
  email: string;
  password: string;
}

export interface LoginData {
  username: string;
  password: string;
}

export interface ChangePasswordData {
  currentPassword: string;
  newPassword: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface ProfileResponse {
  id: number;
  username: string;
  email: string;
  is_active: boolean;
  role: string;
}

export interface ProfileUpdateData {
  username?: string | null;
  email?: string | null;
}

const persistTokens = ({ access_token, refresh_token }: TokenResponse) => {
  localStorage.setItem('accessToken', access_token);
  if (refresh_token) {
    localStorage.setItem('refreshToken', refresh_token);
  }
};

export const clearTokens = () => {
  localStorage.removeItem('accessToken');
  localStorage.removeItem('refreshToken');
};

// Регистрация
export const register = async (data: RegisterData): Promise<TokenResponse> => {
  const response = await api.post<TokenResponse>('/auth/register', data);
  persistTokens(response.data);
  return response.data;
};

// Логин
export const login = async (data: LoginData): Promise<TokenResponse> => {
  const response = await api.post<TokenResponse>('/auth/login', data);
  persistTokens(response.data);
  return response.data;
};

// Логаут
export const logout = async (): Promise<void> => {
  clearTokens();
};

// Смена пароля
export const changePassword = async (data: ChangePasswordData): Promise<TokenResponse> => {
  const response = await api.post<TokenResponse>('/auth/change-password', {
    current_password: data.currentPassword,
    new_password: data.newPassword,
  });
  persistTokens(response.data);
  return response.data;
};

// Проверка авторизации
export const isAuthenticated = (): boolean => {
  return !!localStorage.getItem('accessToken');
};

// Получение текущего пользователя
export const getCurrentUser = async (): Promise<ProfileResponse> => {
  const response = await api.get<ProfileResponse>('/auth/profile');
  return response.data;
};

// Обновление профиля
export const updateProfile = async (data: ProfileUpdateData): Promise<ProfileResponse> => {
  const response = await api.put<ProfileResponse>('/auth/profile', data);
  return response.data;
};
