import React, { useState } from 'react';
import { UtensilsCrossed } from 'lucide-react';
import { resolveMediaUrl } from '../../services/httpClient';

interface FoodImageProps {
  src?: string | null;
  alt: string;
  className?: string;
  iconClassName?: string;
}

export const FoodImage: React.FC<FoodImageProps> = ({
  src,
  alt,
  className = 'w-full h-full object-cover',
  iconClassName = 'w-9 h-9 text-brand-orange/50',
}) => {
  const [failed, setFailed] = useState(false);
  const resolved = resolveMediaUrl(src);

  if (!resolved || failed) {
    return <UtensilsCrossed className={iconClassName} />;
  }

  return (
    <img
      src={resolved}
      alt={alt}
      className={className}
      onError={() => setFailed(true)}
    />
  );
};
