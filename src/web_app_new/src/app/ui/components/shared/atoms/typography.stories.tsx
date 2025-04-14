import { Meta, StoryObj } from '@storybook/react';
import Typography from './typography';

export default {
    title: 'Shared/Atoms/Typography',
    component: Typography,
} as Meta<typeof Typography>;

export const Default: StoryObj<typeof Typography> = {
    args: {
        variant: 'p',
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