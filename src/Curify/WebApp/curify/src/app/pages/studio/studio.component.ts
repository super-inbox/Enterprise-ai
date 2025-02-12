import { Component } from '@angular/core';
import { NzButtonModule } from 'ng-zorro-antd/button';
import { NzTableModule } from 'ng-zorro-antd/table';
import { NzSpaceModule } from 'ng-zorro-antd/space';
import { NzDropDownModule } from 'ng-zorro-antd/dropdown';
import { NzIconModule } from 'ng-zorro-antd/icon';
import { NzMessageService } from 'ng-zorro-antd/message';
import { NzUploadChangeParam, NzUploadFile, NzUploadModule } from 'ng-zorro-antd/upload';
import { NzModalModule, NzModalService } from 'ng-zorro-antd/modal';
import { NzSelectModule } from 'ng-zorro-antd/select';

interface VideoInfo {
  video_name: string;
  file_name: string;
  file_path: string;
}

@Component({
  selector: 'app-studio',
  imports: [
    NzButtonModule,
    NzTableModule,
    NzSpaceModule,
    NzDropDownModule,
    NzIconModule,
    NzUploadModule,
    NzModalModule,
    NzSelectModule
  ],
  templateUrl: './studio.component.html',
  styleUrl: './studio.component.scss'
})
export class StudioComponent {
  constructor(
    private messageService: NzMessageService,
    private modalService: NzModalService
  ) {}
  
  isVisible = false;
  selectedData: any;
  selectedVideoUrl: string = '';
  selectedLanguage = 'zh';

  listOfData: VideoInfo[] = [
    {
      video_name: '1.mp4',
      file_name: 'demo1',
      file_path: "assets/videos/1.mp4"
    },
    {
      video_name: '2.mp4',
      file_name: 'demo2',
      file_path: "assets/videos/2.mp4"
    },
    {
      video_name: '3.mp4',
      file_name: 'demo3',
      file_path: "assets/videos/3.mp4"
    }
  ];

  downloadVideo(data: VideoInfo): void {
    const link = document.createElement('a');
    link.href = data.file_path;
    link.download = data.file_name || 'video.mp4';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  }

  changeSubtitleLanguage(language: string): void {
    this.selectedLanguage = language;
    this.loadSubtitle(language); // 加载对应语言的字幕
  }

  loadSubtitle(language: string): void {
    const payload = {
      video_url: this.selectedVideoUrl,
      language: language,
    };

    // this.http.post(this.apiUrl, payload).subscribe(
    //   (response: any) => {
    //     this.translatedSubtitle = response.translated_text; // 假设返回字段为 translated_text
    //   },
    //   (error) => {
    //     this.msg.error('Failed to load subtitle');
    //     console.error('Error loading subtitle:', error);
    //   }
    // );
  }

  handleUploadChange(info: NzUploadChangeParam): void {
    if (info.file.status === 'done') {
      this.messageService.success(`${info.file.name} upload success`);
      const newVideo =     {
        video_name: '4.mp4',
        file_name: 'demo4',
        file_path: "assets/videos/3.mp4"
      };
      this.listOfData = [...this.listOfData, newVideo];
    } else if (info.file.status === 'error') {
      this.messageService.error(`${info.file.name} upload fail`);
      const newVideo =     {
        video_name: '4.mp4',
        file_name: 'demo4',
        file_path: "assets/videos/3.mp4"
      };
      this.listOfData = [...this.listOfData, newVideo];
    }
  }

  showPreviewModal(data: VideoInfo): void {
    this.modalService.create({
      nzTitle: 'Preview ' + data.video_name,
      nzContent: `
        <div style="width: 100%; height: 100%; display: flex; justify-content: center; align-items: center;">
          <video controls style="max-width: 100%; max-height: 100%;">
            <source src="${data.file_path}" type="video/mp4" />
            Your browser does not support the video tag.
          </video>
        </div>
      `,
      nzWidth: '80vw',
      nzBodyStyle: { padding: '0', display: 'flex', justifyContent: 'center', alignItems: 'center' },
      nzDraggable: true,
      nzFooter: null,
      nzOnCancel: () => this.handleCancel(),
    });
  }

  showModal(): void {
    this.isVisible = true;
  }

  handleCancel(): void {
    console.log('Button cancel clicked!');
    this.isVisible = false;
    this.selectedVideoUrl = '';
  }

  handleOk(): void {
    this.isVisible = false;
  }
}
