package com.cinema.module.concession.service;

import com.cinema.common.admin.AdminGuard;
import com.cinema.common.constant.ErrorCode;
import com.cinema.common.exception.BizException;
import com.cinema.module.concession.dto.CreateConcessionDTO;
import com.cinema.module.concession.entity.ConcessionOrder;
import com.cinema.module.concession.entity.Product;
import com.cinema.module.concession.mapper.ConcessionMapper;
import com.cinema.module.concession.vo.ConcessionOrderVO;
import com.cinema.module.concession.vo.ProductVO;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.security.SecureRandom;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * 卖品（爆米花、饮品等）。
 *
 * 方案 B：卖品订单与电影票订单完全独立，各自有状态机、取货码与核销。
 * - 下单时按库存原子扣减（防止超卖），取消订单时返还库存；
 * - 金额由服务端按商品价格重算，不采信前端金额；
 * - 取货码在支付成功后生成（与电影票取票码同规则：8 位随机数 + 唯一索引）。
 */
@Service
@RequiredArgsConstructor
public class ConcessionService {

    private static final SecureRandom RANDOM = new SecureRandom();
    private static final DateTimeFormatter NO_TIME = DateTimeFormatter.ofPattern("yyyyMMddHHmmss");

    private final ConcessionMapper concessionMapper;
    private final com.cinema.module.user.service.UserService userService;

    /* ================= 用户端 ================= */

    public List<ProductVO> products(Long cinemaId, Integer status) {
        return concessionMapper.selectProducts(cinemaId, status == null ? 1 : status);
    }

    @Transactional(rollbackFor = Exception.class)
    public ConcessionOrderVO create(Long userId, CreateConcessionDTO dto) {
        userService.assertActive(userId);
        List<CreateConcessionDTO.Item> items = dto.getItems();
        List<Long> ids = items.stream().map(CreateConcessionDTO.Item::getProductId)
                .distinct().toList();
        Map<Long, Product> productMap = concessionMapper.selectByIds(ids).stream()
                .collect(Collectors.toMap(Product::getId, Function.identity()));

        BigDecimal total = BigDecimal.ZERO;
        List<Object[]> snapshot = new ArrayList<>();
        for (CreateConcessionDTO.Item item : items) {
            Product p = productMap.get(item.getProductId());
            if (p == null) {
                throw new BizException(ErrorCode.PARAM_INVALID, "商品不存在或已下架");
            }
            if (!p.getCinemaId().equals(dto.getCinemaId())) {
                throw new BizException(ErrorCode.PARAM_INVALID, "商品不属于所选影院");
            }
            // 原子扣减，库存不足返回 0
            if (concessionMapper.decreaseStock(p.getId(), item.getQuantity()) == 0) {
                throw new BizException(ErrorCode.PARAM_INVALID,
                        "「" + p.getName() + "」库存不足");
            }
            BigDecimal amount = p.getPrice().multiply(BigDecimal.valueOf(item.getQuantity()));
            total = total.add(amount);
            snapshot.add(new Object[]{p.getId(), p.getName(), p.getPrice(), item.getQuantity()});
        }

        ConcessionOrder order = new ConcessionOrder();
        order.setOrderNo("S" + LocalDateTime.now().format(NO_TIME)
                + String.format("%04d", RANDOM.nextInt(10000)));
        order.setUserId(userId);
        order.setCinemaId(dto.getCinemaId());
        order.setTotalAmount(total.setScale(2, java.math.RoundingMode.HALF_UP));
        order.setStatus(0);

        try {
            concessionMapper.insertOrder(order);
        } catch (DuplicateKeyException e) {
            throw new BizException(ErrorCode.SYSTEM_ERROR, "卖品单号生成失败，请重试");
        }

        for (Object[] row : snapshot) {
            concessionMapper.insertItem(order.getId(), (Long) row[0], (String) row[1],
                    (BigDecimal) row[2], (Integer) row[3]);
        }

        ConcessionOrderVO vo = concessionMapper.selectOrder(order.getId(), userId);
        vo.setItems(concessionMapper.selectItems(order.getId()));
        return vo;
    }

    @Transactional(rollbackFor = Exception.class)
    public ConcessionOrderVO pay(Long userId, Long orderId) {
        userService.assertActive(userId);
        ConcessionOrderVO vo = detail(userId, orderId);
        if (vo.getStatus() != 0) {
            throw new BizException(ErrorCode.ORDER_STATUS_INVALID, "订单当前状态不可支付");
        }
        for (int attempt = 1; attempt <= 3; attempt++) {
            String code = String.format("%08d", RANDOM.nextInt(100_000_000));
            try {
                if (concessionMapper.updateToPaid(orderId, userId, code) == 1) {
                    break;
                }
            } catch (DuplicateKeyException e) {
                continue;
            }
            throw new BizException(ErrorCode.SYSTEM_ERROR, "取货码生成失败，请重试");
        }
        return detail(userId, orderId);
    }

    @Transactional(rollbackFor = Exception.class)
    public void cancel(Long userId, Long orderId) {
        ConcessionOrderVO vo = detail(userId, orderId);
        if (vo.getStatus() != 0) {
            throw new BizException(ErrorCode.ORDER_STATUS_INVALID, "只有待支付订单可以取消");
        }
        if (concessionMapper.updateToCancelled(orderId, userId) == 0) {
            throw new BizException(ErrorCode.ORDER_STATUS_INVALID, "订单状态已变更，请刷新后重试");
        }
        for (var item : vo.getItems()) {
            concessionMapper.restoreStock(item.getProductId(), item.getQuantity());
        }
    }

    public List<ConcessionOrderVO> myOrders(Long userId, Integer status) {
        return concessionMapper.selectMyOrders(userId, status);
    }

    public ConcessionOrderVO detail(Long userId, Long orderId) {
        ConcessionOrderVO vo = concessionMapper.selectOrder(orderId, userId);
        if (vo == null) {
            throw new BizException(ErrorCode.ORDER_NOT_FOUND, "卖品订单不存在");
        }
        vo.setItems(concessionMapper.selectItems(orderId));
        return vo;
    }

    /* ================= 管理端 ================= */

    public List<ConcessionOrderVO> adminOrders(Long cinemaId, Integer status) {
        Long scope = AdminGuard.scopeCinemaId(cinemaId);
        return concessionMapper.selectAdminOrders(scope, status);
    }

    /** 核销取货码：已支付置为已取货 */
    @Transactional(rollbackFor = Exception.class)
    public void verify(Long orderId) {
        ConcessionOrderVO vo = concessionMapper.selectAdminOrder(orderId);
        if (vo == null) {
            throw new BizException(ErrorCode.ORDER_NOT_FOUND, "卖品订单不存在");
        }
        AdminGuard.requireCinemaAccess(vo.getCinemaId());
        if (vo.getStatus() != 1) {
            throw new BizException(ErrorCode.ORDER_STATUS_INVALID, "只有已支付订单可以核销");
        }
        concessionMapper.updateToPickedUp(orderId);
    }
}
