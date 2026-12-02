package com.cinema.module.member.mapper;

import com.cinema.module.member.vo.MemberLevelVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

import java.util.List;

@Mapper
public interface MemberLevelMapper {

    /** 按门槛从低到高列出全部等级 */
    List<MemberLevelVO> selectAll();

    MemberLevelVO selectById(@Param("id") Long id);
}
