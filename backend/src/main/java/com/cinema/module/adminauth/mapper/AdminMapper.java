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

    java.util.List<com.cinema.module.adminauth.vo.AdminVO> selectList();

    long countByUsername(@Param("username") String username);

    int insert(com.cinema.module.adminauth.entity.Admin admin);

    int updateStatus(@Param("id") Long id, @Param("status") Integer status);

    int updatePassword(@Param("id") Long id, @Param("password") String password);
}
