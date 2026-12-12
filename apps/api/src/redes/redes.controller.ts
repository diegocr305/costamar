import { Controller, Get, Param } from '@nestjs/common';
import { Roles } from '../common/decorators/roles.decorator';
import { RedesService } from './redes.service';

@Controller('redes')
@Roles('superadmin', 'admin', 'manager')
export class RedesController {
  constructor(private readonly redes: RedesService) {}
  @Get('semanas') semanas() { return this.redes.semanas(); }
  @Get('semanas/:id') semana(@Param('id') id: string) { return this.redes.semana(id); }
}
