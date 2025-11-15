import axios from 'axios';

type ValidationDetail = {
  loc?: Array<string | number>;
  msg?: string;
  type?: string;
};

const formatLocation = (loc?: ValidationDetail['loc']) => {
  if (!loc || !Array.isArray(loc) || loc.length === 0) {
    return '';
  }
  return loc.join('.');
};

export const extractErrorMessages = (error: unknown, fallbackMessage = 'An unexpected error occurred'): string[] => {
  if (axios.isAxiosError(error)) {
    const data = error.response?.data as Record<string, unknown> | undefined;

    if (data) {
      if (typeof data.detail === 'string' && data.detail.trim().length > 0) {
        return [data.detail];
      }

      if (Array.isArray(data.detail)) {
        const items = data.detail
          .map((item) => {
            const detail = item as ValidationDetail;
            const message = detail.msg?.trim();
            const location = formatLocation(detail.loc);
            if (!message) {
              return undefined;
            }
            return location ? `${location}: ${message}` : message;
          })
          .filter((item): item is string => Boolean(item));

        if (items.length > 0) {
          return items;
        }
      }

      if (typeof data.message === 'string' && data.message.trim().length > 0) {
        return [data.message];
      }
    }
  }

  if (error instanceof Error && error.message.trim().length > 0) {
    return [error.message];
  }

  return [fallbackMessage];
};
