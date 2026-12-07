package com.cinema.module.movie.service;

import com.cinema.common.admin.AdminGuard;
import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.common.result.PageResult;
import com.cinema.common.storage.FileStorageService;
import com.cinema.module.movie.dto.MovieQueryDTO;
import com.cinema.module.movie.dto.MovieSaveDTO;
import com.cinema.module.movie.entity.Movie;
import com.cinema.module.movie.mapper.MovieMapper;
import com.cinema.module.movie.vo.MovieVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

import java.util.List;

/**
 * 影片业务。用户端只读，管理端可维护。
 */
@Service
@RequiredArgsConstructor
public class MovieService {

    private static final int MAX_PAGE_SIZE = 50;

    private final MovieMapper movieMapper;
    private final FileStorageService fileStorageService;

    /* ---------------- 用户端 ---------------- */

    public PageResult<MovieVO> page(MovieQueryDTO query) {
        int page = query.getPage() == null || query.getPage() < 1 ? 1 : query.getPage();
        int size = query.getSize() == null || query.getSize() < 1 ? 12 : query.getSize();
        size = Math.min(size, MAX_PAGE_SIZE);

        long total = movieMapper.countByQuery(query);
        if (total == 0) {
            return PageResult.of(0, page, size, List.of());
        }
        int offset = (page - 1) * size;
        return PageResult.of(total, page, size, movieMapper.selectPage(query, offset, size));
    }

    public MovieVO detail(Long id) {
        MovieVO vo = movieMapper.selectDetail(id);
        if (vo == null) {
            throw new BizException(ErrorCode.MOVIE_NOT_FOUND, "影片不存在或已下映");
        }
        return vo;
    }

    /* ---------------- 管理端 ---------------- */

    public PageResult<MovieVO> adminPage(String keyword, Integer status, String period, Integer page, Integer size) {
        int p = page == null || page < 1 ? 1 : page;
        int s = size == null || size < 1 ? 10 : Math.min(size, MAX_PAGE_SIZE);

        long total = movieMapper.countAdmin(keyword, status, period);
        if (total == 0) {
            return PageResult.of(0, p, s, List.of());
        }
        int offset = (p - 1) * s;
        return PageResult.of(total, p, s, movieMapper.selectAdminPage(keyword, status, period, offset, s));
    }

    @Transactional(rollbackFor = Exception.class)
    public MovieVO create(MovieSaveDTO dto) {
        AdminGuard.requireSuperAdmin();

        Movie movie = new Movie();
        movie.setMovieNo(nextMovieNo());
        applySave(movie, dto);
        movie.setStatus(1);
        movieMapper.insert(movie);
        return movieMapper.selectDetail(movie.getId());
    }

    @Transactional(rollbackFor = Exception.class)
    public MovieVO update(Long id, MovieSaveDTO dto) {
        AdminGuard.requireSuperAdmin();
        Movie movie = requireMovie(id);
        applySave(movie, dto);
        movieMapper.update(movie);
        return movieMapper.selectDetail(id);
    }

    @Transactional(rollbackFor = Exception.class)
    public void updateStatus(Long id, Integer status) {
        AdminGuard.requireSuperAdmin();
        requireMovie(id);
        if (status == 0 && movieMapper.countUnfinishedSchedules(id) > 0) {
            throw new BizException(ErrorCode.SCHEDULE_ENDED, "该影片还有未结束的场次，请先下线排片");
        }
        movieMapper.updateStatus(id, status);
    }

    /**
     * 立即上映：把上映日期改为今天。若下映日期已过则顺延 90 天，
     * 避免出现「上映日期在今天、下映日期却在昨天」的矛盾数据。
     */
    @Transactional(rollbackFor = Exception.class)
    public MovieVO release(Long id) {
        AdminGuard.requireSuperAdmin();
        Movie movie = requireMovie(id);
        java.time.LocalDate today = java.time.LocalDate.now();
        java.time.LocalDate offline = movie.getOfflineDate();
        if (offline == null || offline.isBefore(today)) {
            offline = today.plusDays(90);
        }
        movieMapper.updateReleaseDate(id, today, offline);
        return movieMapper.selectDetail(id);
    }

    /**
     * 上传海报，立即写入影片记录并返回可访问路径。
     */
    @Transactional(rollbackFor = Exception.class)
    public String uploadPoster(Long id, MultipartFile file) {
        AdminGuard.requireSuperAdmin();
        requireMovie(id);
        String url = fileStorageService.savePoster(file);
        movieMapper.updatePoster(id, url);
        return url;
    }

    private Movie requireMovie(Long id) {
        Movie movie = movieMapper.selectById(id);
        if (movie == null) {
            throw new BizException(ErrorCode.MOVIE_NOT_FOUND, "影片不存在");
        }
        return movie;
    }

    private void applySave(Movie movie, MovieSaveDTO dto) {
        movie.setTitle(dto.getTitle());
        movie.setGenre(dto.getGenre());
        movie.setDirector(dto.getDirector());
        movie.setActors(dto.getActors());
        movie.setCountry(dto.getCountry());
        movie.setLanguage(dto.getLanguage());
        movie.setDuration(dto.getDuration());
        movie.setReleaseDate(dto.getReleaseDate());
        movie.setOfflineDate(dto.getOfflineDate());
        movie.setIntro(dto.getIntro());
    }

    /** 影片编号按现有最大值递增，如 M0009 */
    private String nextMovieNo() {
        String max = movieMapper.selectMaxMovieNo();
        int next = 1;
        if (max != null && max.length() > 1) {
            try {
                next = Integer.parseInt(max.substring(1)) + 1;
            } catch (NumberFormatException ignored) {
                next = 1;
            }
        }
        return String.format("M%04d", next);
    }
}
