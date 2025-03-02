export type VideoStatus = {
    0: 'Unknown';
    1: 'Uploaded';
    2: 'Processing';
    3: 'Ready';
    4: 'Failed';
}

export type Video = {
    id: string;
    videoName: string;
    description: string;
    userId: string;
    filePath: string;
    status: VideoStatus;
    CreatedAt: Date;
    UpdatedAt: Date;
    isDeleted: boolean; // soft delete
    familyId: string;
    language: string;
}