function convertImage(file) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    const objectUrl = URL.createObjectURL(file);

    img.onload = () => {
      URL.revokeObjectURL(objectUrl);

      const canvas = document.createElement('canvas');
      canvas.width = 150;
      canvas.height = 120;

      const ctx = canvas.getContext('2d');
      ctx.drawImage(img, 0, 0, 150, 120);

      const MAX_SIZE = 10240;
      const MIN_QUALITY = 0.05;
      const QUALITY_STEP = 0.05;

      let quality = 0.9;

      function tryEncode() {
        canvas.toBlob(
          (blob) => {
            if (blob === null) {
              reject(new Error('Canvas toBlob returned null for file: ' + file.name));
              return;
            }

            if (blob.size <= MAX_SIZE || quality <= MIN_QUALITY) {
              const baseName = file.name.replace(/\.[^.]+$/, '');
              const filename = baseName + '.jpg';
              resolve({ blob, filename });
            } else {
              quality = Math.round((quality - QUALITY_STEP) * 100) / 100;
              if (quality < MIN_QUALITY) quality = MIN_QUALITY;
              tryEncode();
            }
          },
          'image/jpeg',
          quality
        );
      }

      tryEncode();
    };

    img.onerror = () => {
      URL.revokeObjectURL(objectUrl);
      reject(new Error('Failed to load image: ' + file.name));
    };

    img.src = objectUrl;
  });
}

function convertAll(files) {
  return Promise.all(Array.from(files).map((file) => convertImage(file)));
}
