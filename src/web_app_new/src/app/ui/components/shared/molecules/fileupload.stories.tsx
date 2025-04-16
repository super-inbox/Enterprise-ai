import { Meta, StoryObj } from '@storybook/react';
import FileUpload from './fileupload';

export default {
    title: 'Shared/Molecules/FileUpload',
    component: FileUpload,
    argTypes: {
        onUpload: { action: 'uploaded' },
    },
} as Meta<typeof FileUpload>;

export const Default: StoryObj<typeof FileUpload> = {
    args: {
        label: 'Upload File',
        accept: '.png, .jpg, .jpeg',
        multiple: false,
    },
};

export const MultipleFiles: StoryObj<typeof FileUpload> = {
    args: {
        label: 'Upload Multiple Files',
        accept: '.png, .jpg, .jpeg',
        multiple: true,
    },
};