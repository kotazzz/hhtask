import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router";
import api from "~/lib/axios";
import type { ListResponse } from "~/types/admin";

interface Column<T> {
  key: keyof T;
  label: string;
  render?: (value: T) => React.ReactNode;
}

interface FieldOption {
  label: string;
  value: string | number;
}

interface Field<T> {
  key: keyof T | string; // string for fields not in T but in payload (e.g. password)
  label: string;
  type: "text" | "number" | "email" | "password" | "select" | "checkbox" | "custom";
  options?: FieldOption[];
  required?: boolean;
  requiredOnCreate?: boolean; // Required only when creating, optional when editing
  render?: (value: any, onChange: (newValue: any) => void) => React.ReactNode;
}

interface CrudPageProps<T> {
  title: string;
  apiPath: string;
  columns: Column<T>[];
  fields: Field<T>[];
  transformPayload?: (data: any) => any;
  canCreate?: boolean;
  canEdit?: boolean;
  canDelete?: boolean;
}

export function CrudPage<T extends { id: number }>({
  title,
  apiPath,
  columns,
  fields,
  transformPayload,
  canCreate = true,
  canEdit = true,
  canDelete = true,
}: CrudPageProps<T>) {
  const [items, setItems] = useState<T[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [view, setView] = useState<"list" | "form">("list");
  const [editingItem, setEditingItem] = useState<T | null>(null);
  const [formData, setFormData] = useState<any>({});

  const fetchData = async () => {
    setLoading(true);
    try {
      const res = await api.get<ListResponse<T>>(apiPath);
      setItems(res.data.items);
      setTotal(res.data.total);
    } catch (err: any) {
      setError(err.message || "Не удалось загрузить данные");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [apiPath]);

  const handleCreate = () => {
    setEditingItem(null);
    setFormData({});
    setView("form");
    setError("");
  };

  const handleEdit = (item: T) => {
    setEditingItem(item);
    setFormData(item);
    setView("form");
    setError("");
  };

  const handleDelete = async (id: number) => {
    if (!confirm("Вы уверены?")) return;
    try {
      await api.delete(`${apiPath}/${id}`);
      fetchData();
    } catch (err: any) {
      alert(err.message || "Не удалось удалить");
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      let payload = transformPayload ? transformPayload(formData) : formData;
      // Remove empty password fields when editing
      if (editingItem && payload.password === "") {
        const { password, ...rest } = payload;
        payload = rest;
      }
      if (editingItem) {
        await api.put(`${apiPath}/${editingItem.id}`, payload);
      } else {
        await api.post(apiPath, payload);
      }
      setView("list");
      fetchData();
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || "Операция не удалась");
    }
  };

  if (loading && view === "list" && items.length === 0) {
    return <div className="p-4 text-gray-500 dark:text-gray-400">Загрузка...</div>;
  }

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-semibold text-gray-900 dark:text-white">{title}</h2>
        {view === "list" && canCreate && (
          <button
            onClick={handleCreate}
            className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors"
          >
            Создать
          </button>
        )}
        {view === "form" && (
          <button
            onClick={() => setView("list")}
            className="text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white text-sm"
          >
            Отмена
          </button>
        )}
      </div>

      {error && (
        <div className="bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-300 p-3 rounded-md text-sm">
          {error}
        </div>
      )}

      {view === "list" ? (
        <div className="border border-gray-200 dark:border-gray-700 rounded-md overflow-hidden">
          <table className="min-w-full divide-y divide-gray-200 dark:divide-gray-700 bg-white dark:bg-gray-900">
            <thead className="bg-gray-50 dark:bg-gray-800">
              <tr>
                {columns.map((col) => (
                  <th
                    key={String(col.key)}
                    className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider"
                  >
                    {col.label}
                  </th>
                ))}
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                  {(canEdit || canDelete) && "Действия"}
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
              {items.map((item) => (
                <tr key={item.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors">
                  {columns.map((col) => (
                    <td
                      key={String(col.key)}
                      className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 dark:text-gray-100"
                    >
                      {col.render ? col.render(item) : String(item[col.key])}
                    </td>
                  ))}
                  <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                    {canEdit && (
                      <button
                        onClick={() => handleEdit(item)}
                        className="text-blue-600 dark:text-blue-400 hover:text-blue-900 dark:hover:text-blue-300 mr-4"
                      >
                        Редактировать
                      </button>
                    )}
                    {canDelete && (
                      <button
                        onClick={() => handleDelete(item.id)}
                        className="text-red-600 dark:text-red-400 hover:text-red-900 dark:hover:text-red-300"
                      >
                        Удалить
                      </button>
                    )}
                  </td>
                </tr>
              ))}
              {items.length === 0 && (
                <tr>
                  <td
                    colSpan={columns.length + 1}
                    className="px-6 py-12 text-center text-gray-500 dark:text-gray-400"
                  >
                    Элементы не найдены
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-md p-6 max-w-2xl">
          <div className="space-y-4">
            {fields.map((field) => (
              <div key={String(field.key)}>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  {field.label}
                </label>
                {field.type === "custom" && field.render ? (
                  field.render(formData[field.key], (newValue) =>
                    setFormData({ ...formData, [field.key]: newValue })
                  )
                ) : field.type === "select" ? (
                  <select
                    value={formData[field.key] || ""}
                    onChange={(e) =>
                      setFormData({ ...formData, [field.key]: e.target.value })
                    }
                    className="w-full rounded-md border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-gray-900 dark:text-white shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm p-2 border"
                    required={field.requiredOnCreate ? !editingItem : field.required}
                  >
                    <option value="">Выберите...</option>
                    {field.options?.map((opt) => (
                      <option key={opt.value} value={opt.value}>
                        {opt.label}
                      </option>
                    ))}
                  </select>
                ) : field.type === "checkbox" ? (
                  <input
                    type="checkbox"
                    checked={!!formData[field.key]}
                    onChange={(e) =>
                      setFormData({ ...formData, [field.key]: e.target.checked })
                    }
                    className="h-4 w-4 rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                  />
                ) : (
                  <input
                    type={field.type}
                    value={formData[field.key] || ""}
                    onChange={(e) =>
                      setFormData({ ...formData, [field.key]: e.target.value })
                    }
                    placeholder={field.type === "password" && editingItem ? "Оставьте пустым, чтобы не менять" : ""}
                    className="w-full rounded-md border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-gray-900 dark:text-white shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm p-2 border"
                    required={field.requiredOnCreate ? !editingItem : field.required}
                  />
                )}
              </div>
            ))}
          </div>
          <div className="mt-6 flex justify-end gap-3">
            <button
              type="button"
              onClick={() => setView("list")}
              className="px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm text-sm font-medium text-gray-700 dark:text-gray-300 bg-white dark:bg-gray-800 hover:bg-gray-50 dark:hover:bg-gray-700"
            >
              Отмена
            </button>
            <button
              type="submit"
              className="px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
            >
              Сохранить
            </button>
          </div>
        </form>
      )}
    </div>
  );
}
