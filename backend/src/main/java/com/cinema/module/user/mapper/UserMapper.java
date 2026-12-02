package com.cinema.module.user.mapper;

import com.cinema.module.user.entity.User;
import com.cinema.module.user.vo.UserVO;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

@Mapper
public interface UserMapper {

    /** 按手机号查完整用户（登录用，含密码哈希） */
    User selectByPhone(@Param("phone") String phone);

    /** 按 ID 查展示信息（关联会员等级） */
    UserVO selectVOById(@Param("id") Long id);

    /** 新增用户，回填自增主键 */
    int insert(User user);

    /** 按 ID 更新业务编号（插入后生成，依赖自增主键） */
    int updateUserNo(@Param("id") Long id, @Param("userNo") String userNo);

    /** 统计手机号是否已存在 */
    int countByPhone(@Param("phone") String phone);
}
