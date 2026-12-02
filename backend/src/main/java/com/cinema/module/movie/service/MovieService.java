package com.cinema.module.movie.service;

import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.common.result.PageResult;
import com.cinema.module.movie.dto.MovieQueryDTO;
import com.cinema.module.movie.mapper.MovieMapper;
import com.cinema.module.movie.vo.MovieVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.List;

/**
 * 影片查询业务。当前仅有只读能力，编辑与上架在管理端实现。
 */
@Service
@RequiredArgsConstructor
public class MovieService {

    private static final int MAX_PAGE_SIZE = 50;

    private final MovieMapper movieMapper;

    public PageResult<MovieVO> page(MovieQueryDTO query) {
        int page = query.getPage() == null || query.getPage() < 1 ? 1 : query.getPage();
        int size = query.getSize() == null || query.getSize() < 1 ? 12 : query.getSize();
        size = Math.min(size, MAX_PAGE_SIZE);

        long total = movieMapper.countByQuery(query);
        if (total == 0) {
            return PageResult.of(0, page, size, List.of());
        }

        int offset = (page - 1) * size;
        List<MovieVO> records = movieMapper.selectPage(query, offset, size);
        return PageResult.of(total, page, size, records);
    }

    public MovieVO detail(Long id) {
        MovieVO vo = movieMapper.selectDetail(id);
        if (vo == null) {
            throw new BizException(ErrorCode.MOVIE_NOT_FOUND, "影片不存在或已下映");
        }
        return vo;
    }
}
