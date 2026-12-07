package com.cinema.module.adminauth.mapper;

import com.cinema.module.adminauth.entity.Admin;
import com.cinema.module.adminauth.vo.AdminVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

@Mapper
public interface AdminMapper {

    Admin selectByUsername(@Param("username") String username);

    AdminVO selectVOById(@Param("id") Long id);

    int updateLastLogin(@Param("id") Long id);
}
