import React from 'react';
import clsx from 'clsx';

type TypographyProps = {
    variant?: 'h1' | 'h2' | 'h3' | 'body' | 'paragraph' | 'caption';
    className?: string;
    children: React.ReactNode;
};

const Typography: React.FC<TypographyProps> = ({ variant = 'body', className, children }) => {
    const baseStyles = 'text-gray-800';
    const variantStyles = {
        h1: 'text-4xl font-bold',
        h2: 'text-3xl font-semibold',
        h3: 'text-2xl font-medium',
        body: 'text-base',
        paragraph: 'text-base leading-relaxed',
        caption: 'text-sm text-gray-500',
    };

    const Component: React.ElementType = variant === 'paragraph' ? 'p' : variant === 'caption' ? 'span' : variant;
    console.log(Component, variant, children);

    return (
        <Component className={clsx(baseStyles, variantStyles[variant as keyof typeof variantStyles], 'font-sans', className)}>
            {children}
        </Component>
    );
};

export default Typography;