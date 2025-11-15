import { useNavigate, Link } from "react-router";
import { useAuth } from "../context/AuthContext";
import { useState } from "react";

export default function ProfileRoute() {
  const navigate = useNavigate();
  const { user, logout, updateProfile, loading, isAuthenticated } = useAuth();
  const [isEditing, setIsEditing] = useState(false);
  const [formData, setFormData] = useState({
    username: '',
    email: '',
  });
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const handleEditClick = () => {
    setFormData({
      username: user?.username || '',
      email: user?.email || '',
    });
    setIsEditing(true);
    setError('');
    setSuccess('');
  };

  const handleCancelEdit = () => {
    setIsEditing(false);
    setError('');
    setSuccess('');
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setIsSubmitting(true);

    try {
      const updateData: { username?: string | null; email?: string | null } = {};
      
      if (formData.username && formData.username !== user?.username) {
        updateData.username = formData.username;
      }
      if (formData.email && formData.email !== user?.email) {
        updateData.email = formData.email;
      }

      if (Object.keys(updateData).length === 0) {
        setError('Нет изменений для сохранения');
        setIsSubmitting(false);
        return;
      }

      await updateProfile(updateData);
      setSuccess('Профиль успешно обновлен!');
      setIsEditing(false);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Не удалось обновить профиль');
    } finally {
      setIsSubmitting(false);
    }
  };

  if (loading) {
    return (
      <section className="max-w-2xl mx-auto">
        <div className="rounded-lg border border-gray-200 dark:border-gray-800 p-6 bg-white dark:bg-gray-900 shadow-sm">
          <p>Загрузка...</p>
        </div>
      </section>
    );
  }

  if (!isAuthenticated || !user) {
    return (
      <section className="max-w-2xl mx-auto">
        <div className="rounded-lg border border-gray-200 dark:border-gray-800 p-6 bg-white dark:bg-gray-900 shadow-sm">
          <p className="mb-4">Вам необходимо войти, чтобы просмотреть эту страницу.</p>
          <Link to="/login" className="text-blue-600 dark:text-blue-400 hover:underline">
            Перейти к входу
          </Link>
        </div>
      </section>
    );
  }

  return (
    <section className="max-w-2xl mx-auto">
      <div className="rounded-lg border border-gray-200 dark:border-gray-800 p-6 bg-white dark:bg-gray-900 shadow-sm">
        <div className="flex items-center gap-4">
          <div className="w-16 h-16 bg-linear-to-br from-gray-200 to-gray-300 dark:from-gray-800 dark:to-gray-700 rounded-full flex items-center justify-center text-2xl font-semibold text-gray-700 dark:text-gray-200">
            {user.username?.[0]?.toUpperCase() ?? user.email?.[0]?.toUpperCase() ?? "U"}
          </div>
          <div className="flex-1">
            <h2 className="text-xl font-medium">{user.username}</h2>
            <p className="text-sm text-gray-500 dark:text-gray-400">{user.email}</p>
          </div>
        </div>

        {success && (
          <div className="mt-4 p-3 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-md">
            <p className="text-sm text-green-800 dark:text-green-200">{success}</p>
          </div>
        )}

        {error && (
          <div className="mt-4 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-md">
            <p className="text-sm text-red-800 dark:text-red-200">{error}</p>
          </div>
        )}

        {isEditing ? (
          <form onSubmit={handleSubmit} className="mt-6 space-y-4">
            <div>
              <label htmlFor="username" className="block text-sm font-medium mb-1">
                Имя пользователя
              </label>
              <input
                type="text"
                id="username"
                value={formData.username}
                onChange={(e) => setFormData({ ...formData, username: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-700 rounded-md bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                minLength={3}
                maxLength={50}
                required
              />
            </div>

            <div>
              <label htmlFor="email" className="block text-sm font-medium mb-1">
                Электронная почта
              </label>
              <input
                type="email"
                id="email"
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-700 rounded-md bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                required
              />
            </div>

            <div className="flex gap-3">
              <button
                type="submit"
                disabled={isSubmitting}
                className="flex-1 px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white rounded-md text-sm"
              >
                {isSubmitting ? 'Сохранение...' : 'Сохранить изменения'}
              </button>
              <button
                type="button"
                onClick={handleCancelEdit}
                disabled={isSubmitting}
                className="flex-1 px-4 py-2 border border-gray-300 dark:border-gray-700 rounded-md text-sm hover:bg-gray-50 dark:hover:bg-gray-800"
              >
                Отмена
              </button>
            </div>
          </form>
        ) : (
          <div className="mt-6 space-y-3">
            <button
              onClick={handleEditClick}
              className="w-full px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-md text-sm"
            >
              Редактировать профиль
            </button>
            <Link
              to="/change-password"
              className="block px-4 py-2 border border-gray-300 dark:border-gray-700 rounded-md text-sm text-center hover:bg-gray-50 dark:hover:bg-gray-800"
            >
              Изменить пароль
            </Link>
            <button
              onClick={handleLogout}
              className="w-full px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-md text-sm"
            >
              Выйти
            </button>
          </div>
        )}
      </div>
    </section>
  );
}
