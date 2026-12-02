package com.cinema.module.movie.mapper;

import com.cinema.module.movie.dto.MovieQueryDTO;
import com.cinema.module.movie.vo.MovieVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

@Mapper
public interface MovieMapper {

    List<MovieVO> selectPage(@Param("q") MovieQueryDTO query,
                             @Param("offset") int offset,
                             @Param("size") int size);

    long countByQuery(@Param("q") MovieQueryDTO query);

    MovieVO selectDetail(@Param("id") Long id);
}
