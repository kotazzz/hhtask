import { Link } from "react-router";
import { CrudPage } from "~/components/admin/Crud";
import type { Resource } from "~/types/admin";
import { PermissionBadges } from "~/components/admin/PermissionBadges";

export default function Resources() {
  return (
    <div className="p-6">
      <CrudPage<Resource>
        title="My Resources"
        apiPath="/resources"
        canCreate={false}
        canEdit={false}
        canDelete={false}
        columns={[
          { 
            key: "name", 
            label: "Name",
            render: (r) => (
              <Link 
                to={`/resources/${r.id}`}
                className="text-blue-600 hover:underline font-medium"
              >
                {r.name}
              </Link>
            )
          },
          { key: "description", label: "Description" },
          { 
            key: "user_actions", 
            label: "My Permissions",
            render: (r) => r.user_actions !== undefined ? <PermissionBadges value={r.user_actions} /> : null
          }
        ]}
        fields={[]}
      />
    </div>
  );
}
