package com.cinema.module.comment.mapper;

import com.cinema.module.comment.vo.CommentAdminVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

@Mapper
public interface CommentMapper {

    List<CommentAdminVO> selectAdminPage(@Param("status") Integer status,
                                         @Param("offset") int offset,
                                         @Param("size") int size);

    long countAdmin(@Param("status") Integer status);

    CommentAdminVO selectById(@Param("id") Long id);

    int updateStatus(@Param("id") Long id, @Param("status") Integer status);
}
