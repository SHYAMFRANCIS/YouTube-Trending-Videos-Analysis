import type { ButtonHTMLAttributes, ReactNode } from 'react';
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  children: ReactNode;
  variant?: 'primary' | 'ghost' | 'danger';
  className?: string;
}

export function Button({ children, variant = 'primary', className, ...props }: ButtonProps) {
  const variants = {
    primary: 'bg-brand text-white hover:bg-brand-hover shadow-glow hover:shadow-glow-lg',
    ghost: 'bg-white/5 text-text-secondary hover:bg-white/10 border border-white/10',
    danger: 'bg-status-error text-white hover:opacity-90',
  };

  return (
    <button
      className={cn(
        'px-4 py-2 rounded-lg font-medium transition-all active:scale-95 disabled:opacity-50 disabled:pointer-events-none min-h-touch min-w-touch',
        variants[variant],
        className
      )}
      {...props}
    >
      {children}
    </button>
  );
}
