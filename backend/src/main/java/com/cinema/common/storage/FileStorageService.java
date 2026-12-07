package com.cinema.common.storage;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.List;
import java.util.UUID;

/**
 * 本地文件存储。目前只用于影片海报，存放于 uploads/posters 下。
 */
@Service
public class FileStorageService {

    private static final long MAX_POSTER_SIZE = 5L * 1024 * 1024;
    private static final List<String> ALLOWED_EXT = List.of("jpg", "jpeg", "png", "webp");

    private final Path posterDir;

    public FileStorageService(@Value("${app.upload-dir:./uploads}") String uploadDir) throws IOException {
        Path root = Paths.get(uploadDir).toAbsolutePath().normalize();
        this.posterDir = root.resolve("posters");
        Files.createDirectories(this.posterDir);
    }

    /**
     * 保存海报，返回可直接访问的相对路径，例如 /uploads/posters/xxx.jpg
     */
    public String savePoster(MultipartFile file) {
        if (file == null || file.isEmpty()) {
            throw new BizException(ErrorCode.PARAM_INVALID, "请选择要上传的图片");
        }
        if (file.getSize() > MAX_POSTER_SIZE) {
            throw new BizException(ErrorCode.PARAM_INVALID, "图片不能超过 5MB");
        }

        String ext = extensionOf(file.getOriginalFilename());
        if (!ALLOWED_EXT.contains(ext)) {
            throw new BizException(ErrorCode.PARAM_INVALID, "仅支持 jpg、png、webp 格式");
        }
        String contentType = file.getContentType();
        if (contentType == null || !contentType.startsWith("image/")) {
            throw new BizException(ErrorCode.PARAM_INVALID, "文件不是有效的图片");
        }

        String filename = UUID.randomUUID().toString().replace("-", "") + "." + ext;
        try {
            file.transferTo(posterDir.resolve(filename));
        } catch (IOException e) {
            throw new BizException(ErrorCode.FILE_UPLOAD_FAILED, "图片保存失败，请重试");
        }
        return "/uploads/posters/" + filename;
    }

    private String extensionOf(String filename) {
        if (filename == null) {
            return "";
        }
        int dot = filename.lastIndexOf('.');
        if (dot < 0 || dot == filename.length() - 1) {
            return "";
        }
        return filename.substring(dot + 1).toLowerCase();
    }
}
