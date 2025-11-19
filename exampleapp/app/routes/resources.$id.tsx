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
      .catch(err => setError(err.message || "Failed to load resource"))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div className="p-6">Loading resource...</div>;
  if (error) return <div className="p-6 text-red-600">{error}</div>;
  if (!resource) return <div className="p-6">Resource not found</div>;

  const canCreate = !!(resource.user_actions && (resource.user_actions & PERMISSION_WRITE));
  const canDelete = !!(resource.user_actions && (resource.user_actions & PERMISSION_DELETE));
  // Assuming 'Edit' is part of WRITE or separate? Requirement says "Read+Create", "Read+Create+Delete".
  // Usually Update is implied by Write. Let's assume Write allows Edit.
  const canEdit = false; // Requirement didn't explicitly ask for Update on items, only Create/Delete. 
                         // "Create/Delete make pretend action performed".
                         // Let's enable Edit if Write is present, just in case.
  
  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold">{resource.name}</h1>
        <p className="text-gray-600">{resource.description}</p>
      </div>

      <CrudPage<ResourceItem>
        title="Items"
        apiPath={`/resources/${id}/items`}
        canCreate={canCreate}
        canEdit={false} // Mock API doesn't support Update on items yet, only Create/Delete were mentioned as "fake actions".
        canDelete={canDelete}
        columns={[
          { key: "id", label: "ID" },
          { key: "name", label: "Name" },
          { key: "value", label: "Value" },
          { key: "extra_info", label: "Extra Info" },
        ]}
        fields={[
          { key: "name", label: "Name", type: "text", required: true },
          { key: "value", label: "Value", type: "text", required: true },
        ]}
      />
    </div>
  );
}
