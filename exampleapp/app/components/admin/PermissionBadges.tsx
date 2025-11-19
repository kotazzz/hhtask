import type { CSSProperties } from "react";

export interface PermissionDefinition {
  value: number;
  label: string;
  color?: string;
}

export const DEFAULT_PERMISSIONS: PermissionDefinition[] = [
  { value: 1, label: "Чтение", color: "#3b82f6" },
  { value: 2, label: "Запись", color: "#10b981" },
  { value: 4, label: "Удаление", color: "#ef4444" },
];

interface PermissionBadgesProps {
  value: number;
  permissions?: PermissionDefinition[];
  style?: CSSProperties;
}

export function PermissionBadges({ 
  value, 
  permissions = DEFAULT_PERMISSIONS,
  style 
}: PermissionBadgesProps) {
  const active = permissions.filter(p => (value & p.value) === p.value);

  if (active.length === 0) {
    return <span style={{ color: "#9ca3af", ...style }}>Нет прав</span>;
  }

  return (
    <div style={{ display: "flex", gap: "6px", flexWrap: "wrap", ...style }}>
      {active.map((perm) => (
        <span
          key={perm.value}
          style={{
            display: "inline-block",
            padding: "2px 8px",
            borderRadius: "12px",
            fontSize: "12px",
            fontWeight: 500,
            backgroundColor: perm.color || "#6366f1",
            color: "white",
          }}
        >
          {perm.label}
        </span>
      ))}
    </div>
  );
}
