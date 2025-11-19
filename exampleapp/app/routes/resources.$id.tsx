import { useEffect, useState } from "react";
import { useParams } from "react-router";
import { CrudPage } from "~/components/admin/Crud";
import api from "~/lib/axios";
import type { Resource, ResourceItem } from "~/types/admin";

// Permission bitmasks from backend
const PERMISSION_READ = 1;
const PERMISSION_WRITE = 2;
const PERMISSION_DELETE = 4;

export default function ResourceItems() {
  const { id } = useParams();
  const [resource, setResource] = useState<Resource | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!id) return;
    api.get<Resource>(`/resources/${id}`)
      .then(res => setResource(res.data))
      .catch(err => setError(err.message || "Не удалось загрузить ресурс"))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div className="p-6">Загрузка ресурса...</div>;
  if (error) return <div className="p-6 text-red-600">{error}</div>;
  if (!resource) return <div className="p-6">Ресурс не найден</div>;

  const canCreate = !!(resource.user_actions && (resource.user_actions & PERMISSION_WRITE));
  const canDelete = !!(resource.user_actions && (resource.user_actions & PERMISSION_DELETE));
  const canEdit = canCreate;
  
  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold">{resource.name}</h1>
        <p className="text-gray-600">{resource.description}</p>
      </div>

      <CrudPage<ResourceItem>
        title="Элементы"
        apiPath={`/resources/${id}/items`}
        canCreate={canCreate}
        canEdit={canEdit}
        canDelete={canDelete}
        columns={[
          { key: "id", label: "ID" },
          { key: "name", label: "Название" },
          { key: "value", label: "Значение" },
          { key: "extra_info", label: "Доп. информация" },
        ]}
        fields={[
          { key: "name", label: "Название", type: "text", required: true },
          { key: "value", label: "Значение", type: "text", required: true },
        ]}
      />
    </div>
  );
}
