package com.cinema.module.movie.mapper;

import com.cinema.module.movie.dto.MovieQueryDTO;
import com.cinema.module.movie.entity.Movie;
import com.cinema.module.movie.vo.MovieVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

@Mapper
public interface MovieMapper {

    /* ---------------- 用户端 ---------------- */

    List<MovieVO> selectPage(@Param("q") MovieQueryDTO query,
                             @Param("offset") int offset,
                             @Param("size") int size);

    long countByQuery(@Param("q") MovieQueryDTO query);

    MovieVO selectDetail(@Param("id") Long id);

    /* ---------------- 管理端 ---------------- */

    List<MovieVO> selectAdminPage(@Param("keyword") String keyword,
                                  @Param("status") Integer status,
                                  @Param("period") String period,
                                  @Param("offset") int offset,
                                  @Param("size") int size);

    long countAdmin(@Param("keyword") String keyword,
                    @Param("status") Integer status,
                    @Param("period") String period);

    Movie selectById(@Param("id") Long id);

    String selectMaxMovieNo();

    int insert(Movie movie);

    int update(Movie movie);

    int updateStatus(@Param("id") Long id, @Param("status") Integer status);

    /** 立即上映：把上映日期改为今天，必要时顺延下映日期 */
    int updateReleaseDate(@Param("id") Long id,
                          @Param("releaseDate") java.time.LocalDate releaseDate,
                          @Param("offlineDate") java.time.LocalDate offlineDate);

    int updatePoster(@Param("id") Long id, @Param("poster") String poster);

    long countUnfinishedSchedules(@Param("movieId") Long movieId);
}
