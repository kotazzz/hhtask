import { CrudPage } from "~/components/admin/Crud";
import type { Resource } from "~/types/admin";

export default function ResourcesList() {
  return (
    <CrudPage<Resource>
      title="Resources"
      apiPath="/resources"
      columns={[
        { key: "id", label: "ID" },
        { key: "name", label: "Name" },
        { key: "description", label: "Description" },
      ]}
      fields={[
        { key: "name", label: "Name", type: "text", required: true },
        { key: "description", label: "Description", type: "text" },
      ]}
    />
  );
}
