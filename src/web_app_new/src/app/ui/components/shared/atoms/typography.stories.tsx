import { Meta, StoryObj } from '@storybook/react';
import Typography from './typography';

export default {
    title: 'Shared/Atoms/Typography',
    component: Typography,
    argTypes: {
        variant: {
            control: { type: 'select' },
            options: ['h1', 'h2', 'h3', 'body1', 'body2', 'caption'],
        },
        color: {
            control: { type: 'color' },
        },
        children: {
            control: { type: 'text' },
        },
    },
} as Meta<typeof Typography>;

export const Default: StoryObj<typeof Typography> = {
    args: {
        variant: 'body',
        children: 'This is a sample text',
    },
};

export const Heading: StoryObj<typeof Typography> = {
    args: {
        variant: 'h1',
        children: 'This is a heading',
    },
};

export const Caption: StoryObj<typeof Typography> = {
    args: {
        variant: 'caption',
        children: 'This is a caption',
    },
};