import { useState, useEffect } from "react";
import type { PermissionDefinition } from "./PermissionBadges";
import { DEFAULT_PERMISSIONS } from "./PermissionBadges";

interface PermissionEditorProps {
  value: number;
  onChange: (newValue: number) => void;
  permissions?: PermissionDefinition[];
  label?: string;
}

export function PermissionEditor({
  value,
  onChange,
  permissions = DEFAULT_PERMISSIONS,
  label = "Права доступа",
}: PermissionEditorProps) {
  const [selected, setSelected] = useState<number>(value);

  useEffect(() => {
    setSelected(value);
  }, [value]);

  const handleToggle = (permValue: number) => {
    const newValue = selected ^ permValue; // XOR toggles the bit
    setSelected(newValue);
    onChange(newValue);
  };

  const isActive = (permValue: number) => (selected & permValue) === permValue;

  return (
    <div className="flex flex-col gap-3">
      {label && (
        <label className="text-sm font-medium text-gray-700 dark:text-gray-300">
          {label}
        </label>
      )}
      
      <div className="flex flex-col gap-2">
        {permissions.map((perm) => {
          const active = isActive(perm.value);
          return (
            <label
              key={perm.value}
              className={`
                flex items-center gap-3 p-3 rounded-lg border-2 cursor-pointer
                transition-all duration-200 select-none
                ${active 
                  ? 'border-indigo-500 dark:border-indigo-400 bg-indigo-50 dark:bg-indigo-950/50' 
                  : 'border-gray-300 dark:border-gray-700 bg-transparent hover:border-gray-400 dark:hover:border-gray-600'
                }
              `}
            >
              <input
                type="checkbox"
                checked={active}
                onChange={() => handleToggle(perm.value)}
                className="w-[18px] h-[18px] cursor-pointer accent-indigo-600 dark:accent-indigo-500"
              />
              
              <span className={`
                text-sm flex-1
                ${active 
                  ? 'font-semibold text-indigo-700 dark:text-indigo-300' 
                  : 'font-normal text-gray-700 dark:text-gray-400'
                }
              `}>
                {perm.label}
              </span>
              
              <span className="text-xs text-gray-500 dark:text-gray-500 font-mono">
                {perm.value}
              </span>
            </label>
          );
        })}
      </div>
      
      <div className="mt-1 text-xs text-gray-600 dark:text-gray-400 font-mono">
        Итоговое значение: {selected}
      </div>
    </div>
  );
}
