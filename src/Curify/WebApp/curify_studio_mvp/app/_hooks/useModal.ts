import { useState } from "react";

/**
 * useModal<T, R>
 * @template T 弹窗接收的数据类型（传入）
 * @template R 弹窗确认返回的数据类型（传出）
 */
export function useModal<T = undefined, R = void>() {
  const [open, setOpen] = useState(false);
  const [inputData, setInputData] = useState<T | undefined>();
  const [resolve, setResolve] = useState<((res: R) => void) | null>(null);

  // 显示弹窗，并通过 Promise 等待用户操作
  const prompt = (d?: T): Promise<R> => {
    setInputData(d);
    setOpen(true);

    return new Promise<R>((res) => {
      setResolve(() => res);
    });
  };

  // 用户点击确认，传出数据
  const confirm = (res: R) => {
    resolve?.(res);
    close();
  };

  // 用户点击关闭或取消
  const close = () => {
    setOpen(false);
    setInputData(undefined);
    setResolve(null);
  };

  return { open, inputData, prompt, confirm, close, };
}
